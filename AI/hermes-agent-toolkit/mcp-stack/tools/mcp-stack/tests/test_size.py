"""mcpsize.py against the tiny INVENTED server in fixtures/tiny_server.py.

Tests that talk to a server need the third-party `mcp` package (decision D4) and are skipped, with the
reason printed, when it is not importable. The expected figures below are computed from the literal
tool JSON written out in this file, not from mcpsize.py.
"""

import importlib.util
import json
import math
import os
import socket
import subprocess
import sys
import time
import unittest

from .helpers import FIXTURES, SIZE, make_env, run

SERVER = os.path.join(FIXTURES, "tiny_server.py")
HAVE_MCP = importlib.util.find_spec("mcp") is not None
HAVE_UVICORN = importlib.util.find_spec("uvicorn") is not None
SKIP = "the 'mcp' package is not installed in this interpreter: mcpsize server tests skipped (see docs/OPERATIONS.md)"

# The two tools of tiny_server.py exactly as an MCP client lists them, compact JSON.
TOOL_JSON = (
    '{"name":"add_numbers","description":"Add two whole numbers.","inputSchema":{"properties":{"a":{"title":"A",'
    '"type":"integer"},"b":{"title":"B","type":"integer"}},"required":["a","b"],"type":"object",'
    '"title":"add_numbersArguments"}}',
    '{"name":"shout","description":"Return the text in upper case.","inputSchema":{"properties":{"text":'
    '{"title":"Text","type":"string"}},"required":["text"],"type":"object","title":"shoutArguments"}}',
)


def expected():
    tools = [json.loads(t) for t in TOOL_JSON]
    rows = []
    for raw, t in zip(TOOL_JSON, tools):
        rows.append({"name": t["name"], "name_chars": len(t["name"]),
                     "description_chars": len(t["description"]),
                     "schema_chars": len(json.dumps(t["inputSchema"], separators=(",", ":"))),
                     "total_chars": len(raw), "words": len(t["description"].split())})
    return rows


class WithoutMcp(unittest.TestCase):
    """These run everywhere."""

    def test_module_has_no_top_level_mcp_import(self):
        with open(SIZE, encoding="utf-8") as f:
            top = [l for l in f.read().splitlines() if l.startswith(("import ", "from "))]
        self.assertFalse([l for l in top if "mcp" in l.split("#")[0].split()[1:2] and "mcpsize" not in l], top)
        self.assertFalse([l for l in top if l.split()[1].split(".")[0] == "mcp"], top)

    def test_no_arguments_is_a_usage_error(self):
        rc, out, err = run(SIZE)
        self.assertEqual(rc, 2)

    def test_stdio_and_http_together_is_a_usage_error(self):
        rc, out, err = run(SIZE, "--stdio", "x", "--http", "http://127.0.0.1:1/")
        self.assertEqual(rc, 2)

    def test_header_env_without_http_is_a_usage_error(self):
        rc, out, err = run(SIZE, "--stdio", "x", "--header-env", "SOME_VAR")
        self.assertEqual(rc, 2)

    def test_header_env_variable_not_set_exits_2_naming_the_variable(self):
        rc, out, err = run(SIZE, "--http", "http://127.0.0.1:1/", "--header-env", "NOT_SET_VAR_X")
        self.assertEqual(rc, 2)
        self.assertIn("NOT_SET_VAR_X", err)

    def test_help_works_without_mcp(self):
        rc, out, err = run(SIZE, "--help")
        self.assertEqual(rc, 0)
        self.assertIn("--header-env", out)


@unittest.skipUnless(HAVE_MCP, SKIP)
class StdioAgainstTheTinyServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cmd = f'{sys.executable} -I -B {SERVER}'
        cls.rc, cls.out, cls.err = run(SIZE, "--stdio", cmd, "--json")
        cls.data = json.loads(cls.out) if cls.rc == 0 else None

    def test_exit_0(self):
        self.assertEqual(self.rc, 0, self.err)

    def test_exact_counts_and_characters(self):
        exp = expected()
        got = self.data["tools"]
        self.assertEqual([r["name"] for r in got], ["add_numbers", "shout"])
        for g, e in zip(got, exp):
            for key in ("name_chars", "description_chars", "schema_chars", "total_chars", "words"):
                self.assertEqual(g[key], e[key], (g["name"], key))
        tot = self.data["total"]
        self.assertEqual(tot["tool_count"], 2)
        self.assertEqual(tot["total_chars"], sum(e["total_chars"] for e in exp))
        self.assertEqual(tot["schema_chars"], sum(e["schema_chars"] for e in exp))
        self.assertEqual(tot["words"], sum(e["words"] for e in exp))

    def test_tokens_are_ceil_of_characters_over_4(self):
        for r in self.data["tools"]:
            self.assertEqual(r["est_tokens"], math.ceil(r["total_chars"] / 4))
        tot = self.data["total"]
        self.assertEqual(tot["est_tokens"], math.ceil(tot["total_chars"] / 4))

    def test_text_report_prints_the_formula_and_the_total(self):
        rc, out, err = run(SIZE, "--stdio", f"{sys.executable} -I -B {SERVER}")
        self.assertEqual(rc, 0, err)
        self.assertIn("ceil(characters / 4)", out)
        self.assertIn("estimate", out)
        self.assertIn("tools: 2", out)
        self.assertIn("TOTAL", out)
        self.assertIn("add_numbers", out)

    def test_a_command_that_does_not_exist_exits_1_with_a_reason(self):
        rc, out, err = run(SIZE, "--stdio", "/no/such/command-here")
        self.assertEqual(rc, 1)
        self.assertIn("unreachable", err)


@unittest.skipUnless(HAVE_MCP and HAVE_UVICORN, SKIP)
class HttpAgainstTheTinyServer(unittest.TestCase):
    SECRET = "Basic planted-secret-value-7f3a"

    def _free_port(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]

    def _start(self):
        port = self._free_port()
        env = make_env(TINY_EXPECT_AUTH=self.SECRET)
        proc = subprocess.Popen([sys.executable, "-I", "-B", SERVER, "--http", str(port)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        self.addCleanup(lambda: (proc.kill(), proc.wait(), proc.stdout.close(), proc.stderr.close()))
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                return port, proc
            except OSError:
                time.sleep(0.1)
        self.fail("the tiny http server did not start")

    def test_header_env_value_is_sent_but_never_printed(self):
        port, proc = self._start()
        env = make_env(MCP_STACK_TEST_AUTH=self.SECRET)
        rc, out, err = run(SIZE, "--http", f"http://127.0.0.1:{port}/mcp", "--header-env", "MCP_STACK_TEST_AUTH",
                           "--json", env=env)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["total"]["tool_count"], 2)
        self.assertNotIn("planted-secret-value-7f3a", out + err)
        proc.kill()
        seen = proc.stdout.read().decode()
        self.assertIn("AUTH_SEEN", seen)          # the server did receive the header value
        self.assertNotIn("planted-secret-value-7f3a", seen)

    def test_unreachable_server_exits_1_and_never_prints_the_header_or_the_query(self):
        port = self._free_port()
        env = make_env(MCP_STACK_TEST_AUTH=self.SECRET)
        rc, out, err = run(SIZE, "--http", f"http://127.0.0.1:{port}/mcp?k=QUERYSECRET", "--header-env",
                           "MCP_STACK_TEST_AUTH", env=env)
        self.assertEqual(rc, 1)
        self.assertIn("unreachable", err)
        self.assertNotIn("planted-secret-value-7f3a", out + err)
        self.assertNotIn("QUERYSECRET", out + err)


if __name__ == "__main__":
    unittest.main()
