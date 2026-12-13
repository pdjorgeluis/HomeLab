"""tiny_server.py - a tiny INVENTED MCP server used only by the mcpsize tests.

    python3 tiny_server.py                    serve over stdio
    python3 tiny_server.py --http PORT        serve over streamable HTTP on 127.0.0.1:PORT

It has two tools. In --http mode, when TINY_EXPECT_AUTH is set it prints `AUTH_SEEN` to its own
standard output for each request whose Authorization header equals that value (never the value).
It needs the third-party `mcp` package, imported inside the functions so that merely reading
this file needs nothing.
"""

import sys


def build():
    from mcp.server.mcpserver import MCPServer

    server = MCPServer("tiny-invented")

    @server.tool(name="add_numbers", description="Add two whole numbers.")
    def add_numbers(a: int, b: int) -> int:
        return a + b

    @server.tool(name="shout", description="Return the text in upper case.")
    def shout(text: str) -> str:
        return text.upper()

    return server


def serve_http(port):
    import os

    import uvicorn

    expect = os.environ.get("TINY_EXPECT_AUTH")

    class Watch:
        def __init__(self, inner):
            self.inner = inner

        async def __call__(self, scope, receive, send):
            if expect and scope["type"] == "http":
                for key, value in scope["headers"]:
                    if key == b"authorization" and value.decode() == expect:
                        print("AUTH_SEEN", flush=True)
            await self.inner(scope, receive, send)

    app = Watch(build().streamable_http_app())
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="error")


def main(argv):
    if len(argv) == 3 and argv[1] == "--http":
        serve_http(int(argv[2]))
    else:
        build().run("stdio")


if __name__ == "__main__":
    main(sys.argv)
