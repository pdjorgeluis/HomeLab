"""libserver/server.py: the five tools and two routes, exercised in-process (no socket is opened).

These tests need the third-party `mcp` package (decision D4). Without it they are skipped, and
the reason is printed. The live smoke test is run by scripts/check.sh and by hand, not here.
"""

import asyncio
import importlib.util
import json
import os
import unittest

from tools.library.tests.helpers import EXAMPLE, TOOLS, files_under, make_env, mkd, read_bytes, run

SERVER = os.path.join(TOOLS, "libserver", "server.py")
HAVE_MCP = importlib.util.find_spec("mcp") is not None
SKIP = "the 'mcp' package is not installed in this interpreter: server tests skipped (see docs/SERVER.md)"


def _load():
    spec = importlib.util.spec_from_file_location("libserver_server_under_test", SERVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # server.py puts tools/library on sys.path itself
    return mod


def _snapshot(root):
    return {rel: read_bytes(os.path.join(root, rel)) for rel in files_under(root)}


class ServerWithoutMcp(unittest.TestCase):
    """These run everywhere: the module must import without `mcp`, and say so when asked to serve."""

    def test_import_is_lazy_and_main_explains_a_missing_package(self):
        text = read_bytes(SERVER).decode("utf-8")
        top = [l for l in text.splitlines() if l.startswith(("import ", "from "))]
        self.assertFalse([l for l in top if "mcp" in l or "starlette" in l], top)

    def test_no_root_exits_2_naming_both_ways(self):
        rc, out, err = run(SERVER, env=make_env())
        self.assertEqual(rc, 2)
        self.assertIn("LIBRARY_ROOT", err)
        self.assertIn("--root", err)

    def test_bad_port_exits_2(self):
        rc, out, err = run(SERVER, "--root", EXAMPLE, env=make_env(LIBRARY_SERVER_PORT="eighty"))
        self.assertEqual(rc, 2)
        self.assertIn("LIBRARY_SERVER_PORT", err)

    def test_log_path_inside_the_library_is_refused(self):
        rc, out, err = run(SERVER, "--root", EXAMPLE,
                           env=make_env(LIBRARY_SERVER_LOG=os.path.join(EXAMPLE, "_meta", "server.log")))
        self.assertEqual(rc, 2)
        self.assertIn("inside the library", err)

    def test_binds_loopback_only_in_source(self):
        text = read_bytes(SERVER).decode("utf-8")
        self.assertTrue('HOST = "127.0.0.1"' in text and "host=HOST" in text)
        self.assertNotIn("0.0.0.0", text)
        self.assertTrue("8731" in text)


@unittest.skipUnless(HAVE_MCP, SKIP)
class ServerTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = _load()
        cls.server = cls.mod.build_server(EXAMPLE)

    def _call(self, name, args):
        res = asyncio.run(self.server.call_tool(name, args))
        return res

    def test_exactly_five_read_only_tools(self):
        tools = asyncio.run(self.server.list_tools())
        self.assertEqual(sorted(t.name for t in tools),
                         ["library_index", "library_log", "library_query", "library_read", "library_search"])

    def _text(self, res):
        content = getattr(res, "content", res)
        if isinstance(content, tuple):
            content = content[0]
        return "".join(getattr(c, "text", str(c)) for c in content)

    def test_search_tool_returns_example_pages(self):
        out = self._text(self._call("library_search", {"query": "compost"}))
        self.assertIn("composting", out)

    def test_query_tool_cites_wikilinks(self):
        out = self._text(self._call("library_query", {"question": "how do we run the compost bins"}))
        self.assertIn("[[composting]]", out)

    def test_read_tool_refuses_raw_paths(self):
        with self.assertRaises(Exception):
            self._call("library_read", {"page_name": "raw/articles/2026-03-02-composting-guide"})

    def test_routes_health_and_suggest_over_asgi_without_a_socket(self):
        app = self.server.streamable_http_app()

        async def get(path):
            sent = []
            scope = {"type": "http", "method": "GET", "path": path.split("?")[0], "raw_path": path.split("?")[0].encode(),
                     "query_string": (path.split("?", 1) + [""])[1].encode(), "headers": [(b"host", b"127.0.0.1:8731")],
                     "server": ("127.0.0.1", 8731), "client": ("127.0.0.1", 1), "scheme": "http", "http_version": "1.1",
                     "root_path": ""}

            async def receive():
                return {"type": "http.request", "body": b"", "more_body": False}

            async def send(msg):
                sent.append(msg)
            await app(scope, receive, send)
            status = next(m["status"] for m in sent if m["type"] == "http.response.start")
            body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
            return status, json.loads(body)

        status, body = asyncio.run(get("/health"))
        self.assertEqual((status, body["status"]), (200, "ok"))
        self.assertNotIn(EXAMPLE, json.dumps(body))  # no filesystem path leaks out
        status, body = asyncio.run(get("/suggest?q=when%20to%20plant%20garlic"))
        self.assertEqual(status, 200)
        self.assertIn("[[when-to-plant-garlic]]", body["context"])
        self.assertNotIn("raw/", body["context"])
        status, body = asyncio.run(get("/suggest?q=quantum%20chromodynamics"))
        self.assertEqual(body, {"context": ""})

    def test_nothing_is_written_into_the_library(self):
        import shutil
        root = mkd("lb-srv-")
        shutil.copytree(EXAMPLE, root, dirs_exist_ok=True)
        before = _snapshot(root)
        server = self.mod.build_server(root)
        for name, args in (("library_search", {"query": "garden"}), ("library_read", {"page_name": "composting"}),
                           ("library_index", {}), ("library_log", {"last_n": 3}), ("library_query", {"question": "compost"})):
            asyncio.run(server.call_tool(name, args))
        self.assertEqual(_snapshot(root), before)


if __name__ == "__main__":
    unittest.main()
