#!/usr/bin/env python3
"""mcpsize.py - measure how big an MCP server's tool list is.

    python3 mcpsize.py (--stdio "CMD ARGS" | --http URL [--header-env NAME]) [--json]

Connects to one server with the third-party `mcp` client, lists its tools and prints, per tool
and in total: the characters of the name, of the description and of the input schema (compact
JSON), the characters of the whole tool as compact JSON `{"name","description","inputSchema"}`,
the words of the description, and an estimated token count `ceil(characters / 4)`. That
estimate is not a tokenizer count; the formula is printed with every report.

`--header-env NAME` reads the value of an Authorization header from the environment variable
NAME. It lives in memory only and is never printed. Exit 0 on success, 1 when the server cannot
be reached or listed (the reason is named; no header and no URL query is echoed), 2 on a usage
error or when the `mcp` package is not installed.

This is the one tool of the project that needs a third-party package (`mcp`, imported inside
`measure` so that `--help` and the tests of everything else work without it). It spawns the
command given to `--stdio`, so give it only a command you would run yourself.
"""

import argparse
import asyncio
import json
import math
import os
import shlex
import sys
from urllib.parse import urlsplit, urlunsplit

ESTIMATOR = "tokens ~ ceil(characters / 4)  (an estimate, not a tokenizer count)"
TIMEOUT_SECONDS = 90


class Unreachable(Exception):
    pass


def est_tokens(chars):
    return math.ceil(chars / 4)


def compact(obj):
    return json.dumps(obj, separators=(",", ":"))


def tool_row(tool):
    """Sizes of one tool as the client lists it (name, description, input schema)."""
    schema = getattr(tool, "input_schema", None)
    if schema is None:
        schema = getattr(tool, "inputSchema", None)
    schema = schema if schema is not None else {}
    desc = tool.description or ""
    whole = compact({"name": tool.name, "description": desc, "inputSchema": schema})
    return {"name": tool.name, "name_chars": len(tool.name), "description_chars": len(desc),
            "schema_chars": len(compact(schema)), "total_chars": len(whole),
            "words": len(desc.split()), "est_tokens": est_tokens(len(whole))}


def summarize(rows):
    total = sum(r["total_chars"] for r in rows)
    return {"tool_count": len(rows),
            "name_chars": sum(r["name_chars"] for r in rows),
            "description_chars": sum(r["description_chars"] for r in rows),
            "schema_chars": sum(r["schema_chars"] for r in rows),
            "total_chars": total, "words": sum(r["words"] for r in rows),
            "est_tokens": est_tokens(total)}


def clean_url(url):
    p = urlsplit(url)
    return urlunsplit((p.scheme, p.netloc.rpartition("@")[2], p.path, "", ""))


def render_text(source, rows, total):
    cols = ("tool", "name", "desc", "schema", "total", "words", "~tokens")
    table = [cols] + [(r["name"], str(r["name_chars"]), str(r["description_chars"]), str(r["schema_chars"]),
                       str(r["total_chars"]), str(r["words"]), str(r["est_tokens"])) for r in rows]
    table.append(("TOTAL", str(total["name_chars"]), str(total["description_chars"]), str(total["schema_chars"]),
                  str(total["total_chars"]), str(total["words"]), str(total["est_tokens"])))
    widths = [max(len(r[i]) for r in table) for i in range(len(cols))]
    out = [f"server: {source}", f"tools: {total['tool_count']}",
           "columns are characters (compact JSON) except words and ~tokens",
           f"estimator: {ESTIMATOR}", ""]
    for r in table:
        out.append("  ".join(c.ljust(widths[0]) if i == 0 else c.rjust(widths[i])
                             for i, c in enumerate(r)).rstrip())
    return "\n".join(out)


async def list_stdio(command):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    argv = shlex.split(command)
    if not argv:
        raise Unreachable("the --stdio command is empty")
    params = StdioServerParameters(command=argv[0], args=argv[1:])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return (await session.list_tools()).tools


async def list_http(url, header_value):
    from mcp import ClientSession
    from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

    headers = {"Authorization": header_value} if header_value else None
    client = create_mcp_http_client(headers=headers)
    async with streamable_http_client(url, http_client=client) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            return (await session.list_tools()).tools


def reason_of(exc, secret):
    """A short reason for a failure: the exception type and message, with the secret removed."""
    leaves = getattr(exc, "exceptions", None)
    while leaves:
        exc = leaves[0]
        leaves = getattr(exc, "exceptions", None)
    text = f"{type(exc).__name__}: {exc}".replace("\n", " ")
    if secret:
        text = text.replace(secret, "***")
    return text[:200]


def measure(args, header_value):
    try:
        import mcp  # noqa: F401  (third-party; the one allowed exception, imported only here)
    except ImportError:
        print("mcpsize: the third-party 'mcp' client package is not installed in this interpreter; "
              "install it (pip install mcp) or run this tool with an interpreter that has it.",
              file=sys.stderr)
        return 2
    try:
        if args.stdio is not None:
            source = "stdio command " + shlex.split(args.stdio)[0] if args.stdio.strip() else "stdio"
            coro = list_stdio(args.stdio)
        else:
            source = "http " + clean_url(args.http)
            coro = list_http(args.http, header_value)
        tools = asyncio.run(asyncio.wait_for(coro, TIMEOUT_SECONDS))
    except BaseException as exc:      # noqa: BLE001  any failure to reach or list is reported, not raised
        if isinstance(exc, KeyboardInterrupt):
            raise
        print(f"mcpsize: server unreachable: {reason_of(exc, header_value)}", file=sys.stderr)
        return 1
    rows = [tool_row(t) for t in tools]
    total = summarize(rows)
    if args.json:
        print(json.dumps({"estimator": ESTIMATOR, "source": source, "total": total, "tools": rows}, indent=1))
    else:
        print(render_text(source, rows, total))
    return 0


def build_parser():
    ap = argparse.ArgumentParser(prog="mcpsize.py",
                                 description="Measure the size of one MCP server's tool list.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--stdio", metavar='"CMD ARGS"', help="start this command and talk MCP over stdio")
    g.add_argument("--http", metavar="URL", help="connect to this streamable-HTTP MCP endpoint")
    ap.add_argument("--header-env", metavar="NAME",
                    help="environment variable holding the value of an Authorization header (--http only)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    return ap


def main(argv=None):
    ap = build_parser()
    args = ap.parse_args(argv)
    header_value = None
    if args.header_env is not None:
        if args.http is None:
            ap.error("--header-env goes with --http")
        header_value = os.environ.get(args.header_env)
        if not header_value:
            print(f"mcpsize: environment variable {args.header_env} is not set or is empty", file=sys.stderr)
            return 2
    return measure(args, header_value)


if __name__ == "__main__":
    sys.exit(main())
