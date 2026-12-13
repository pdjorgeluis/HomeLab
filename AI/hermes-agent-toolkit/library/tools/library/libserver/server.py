#!/usr/bin/env python3
"""The optional read-only library server (MCP over streamable HTTP, plus two small HTTP routes).

    LIBRARY_ROOT=DIR [LIBRARY_SERVER_PORT=8731] python3 -I -B tools/library/libserver/server.py
    (or pass --root DIR instead of LIBRARY_ROOT)

Five read-only tools: library_search, library_read, library_index, library_log, library_query.
HTTP routes: GET /health and GET /suggest?q=...  (the second serves the session-start hook).
Binds 127.0.0.1 only. Writes NOTHING into the library: logging goes to stderr, or to the file named
by LIBRARY_SERVER_LOG (default none; a path inside the library is refused).

This is the one place the project imports a third-party package: `mcp` (and the starlette it brings).
Both are imported lazily, so that everything else in the project, and `--help` here, works without them.
Exit codes: 0 stopped, 1 the server failed, 2 usage, bad root/port/log path, or `mcp` missing.
"""

import os
import sys

_PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/library
if _PARENT not in sys.path:  # `python3 -I` does not put the script's folder on the path
    sys.path.insert(0, _PARENT)

from libserver.core import Library, LibraryError, log_event  # noqa: E402

HOST = "127.0.0.1"          # never changed by a setting: the server is local-only by design
DEFAULT_PORT = 8731         # changeable default; set LIBRARY_SERVER_PORT


def build_server(root):
    """Build the MCP server for the library at `root`. Imports `mcp` here, not at the top."""
    from mcp.server import MCPServer  # third-party; the one allowed exception to stdlib-only

    lib = Library(root)
    server = MCPServer(
        "library",
        title="Library",
        description=("Read-only access to a compiled markdown library: search pages, read a page, "
                     "browse the index, tail the log, or ask a question answered from matching pages."),
        version="1.0.0",
    )

    @server.tool(name="library_search",
                 description="Search compiled library pages by keyword. Returns page names with relevance scores.")
    def tool_search(query: str, max_results: int = 5) -> str:
        return lib.search(query, max_results)

    @server.tool(name="library_read",
                 description="Read a compiled library page by name (for example 'composting'). Returns the body without frontmatter.")
    def tool_read(page_name: str) -> str:
        return lib.read(page_name)

    @server.tool(name="library_index", description="Return the library's index.md catalog of compiled pages.")
    def tool_index() -> str:
        return lib.index()

    @server.tool(name="library_log", description="Return the last N entries of the library's log.md.")
    def tool_log(last_n: int = 10) -> str:
        return lib.log(last_n)

    @server.tool(name="library_query",
                 description="Ask the library a question. Extracts from the best-matching compiled pages and cites them as [[wikilinks]]; it does not reason.")
    def tool_query(question: str) -> str:
        return lib.query(question)

    @server.custom_route("/suggest", methods=["GET"])
    async def suggest_route(request):
        from starlette.responses import JSONResponse
        return JSONResponse({"context": lib.suggest(request.query_params.get("q", ""))})

    @server.custom_route("/health", methods=["GET"])
    async def health_route(request):
        from starlette.responses import JSONResponse
        return JSONResponse({"status": "ok", "pages": len(lib.pages())})

    return server


def _usage_error(message):
    print(f"server.py: {message}", file=sys.stderr)
    return 2


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = os.environ.get("LIBRARY_ROOT", "")
    while argv:
        arg = argv.pop(0)
        if arg == "--root" and argv:
            root = argv.pop(0)
        elif arg in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            return _usage_error(f"unknown argument {arg!r} (see --help)")
    if not root:
        return _usage_error("no library root: pass --root DIR or set LIBRARY_ROOT")
    try:
        port = int(os.environ.get("LIBRARY_SERVER_PORT", str(DEFAULT_PORT)))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        return _usage_error("LIBRARY_SERVER_PORT must be a number from 1 to 65535")
    try:
        lib = Library(root)
    except LibraryError as exc:
        return _usage_error(str(exc))
    log_path = os.environ.get("LIBRARY_SERVER_LOG", "")
    if log_path:
        real_log = os.path.realpath(log_path)
        if real_log == str(lib.root) or real_log.startswith(str(lib.root) + os.sep):
            return _usage_error("LIBRARY_SERVER_LOG points inside the library; the server writes nothing there")
    try:
        server = build_server(lib.root)
    except ImportError as exc:
        return _usage_error(f"the third-party 'mcp' package is required to serve ({exc}); "
                            "everything else, including cli.py, works without it")
    print(f"libserver: serving on http://{HOST}:{port}/mcp  (health: /health, hook: /suggest?q=...)", file=sys.stderr)
    log_event(f"server start port={port}")
    try:
        server.run(transport="streamable-http", host=HOST, port=port, streamable_http_path="/mcp")
    except KeyboardInterrupt:
        log_event("server stop signal=SIGINT")
    except Exception as exc:  # report, never a traceback into a service log
        print(f"libserver: error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
