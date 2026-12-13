"""session-inject.sh: the pre_llm_call hook. Fail-open; talks only to 127.0.0.1; uses a stub server here."""

import http.server
import json
import os
import shutil
import subprocess
import threading
import time
import unittest
import urllib.parse

from tools.library.tests.helpers import TOOLS, make_env

HOOK = os.path.join(TOOLS, "libserver", "session-inject.sh")
HAS_TOOLS = bool(shutil.which("curl", path="/usr/bin:/bin") and shutil.which("bash", path="/usr/bin:/bin"))
PAYLOAD = json.dumps({"is_first_turn": True, "user_message": "when to plant garlic"})


class _Stub(http.server.BaseHTTPRequestHandler):
    seen = []
    delay = 0.0
    reply = {"context": "Relevant library pages: [[alpha]] (a page). Read them for context."}

    def do_GET(self):
        type(self).seen.append(self.path)
        time.sleep(type(self).delay)
        body = json.dumps(type(self).reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def run_hook(payload, port, **extra):
    env = make_env(LIBRARY_SERVER_PORT=str(port), **extra)
    p = subprocess.run(["bash", HOOK], input=payload.encode(), capture_output=True, env=env, timeout=60)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


@unittest.skipUnless(HAS_TOOLS, "curl and bash are needed for the hook tests")
class HookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _Stub.seen = []
        cls.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Stub)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(5)

    def setUp(self):
        _Stub.seen = []
        _Stub.delay = 0.0
        _Stub.reply = {"context": "Relevant library pages: [[alpha]] (a page). Read them for context."}

    def test_first_turn_prints_context_json(self):
        rc, out, _ = run_hook(PAYLOAD, self.port)
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), {"context": _Stub.reply["context"]})
        self.assertEqual(urllib.parse.parse_qs(urllib.parse.urlparse(_Stub.seen[0]).query)["q"], ["when to plant garlic"])

    def test_not_first_turn_prints_nothing_and_asks_nothing(self):
        rc, out, _ = run_hook(json.dumps({"is_first_turn": False, "user_message": "x y"}), self.port)
        self.assertEqual((rc, out), (0, ""))
        self.assertEqual(_Stub.seen, [])

    def test_empty_message_prints_nothing(self):
        rc, out, _ = run_hook(json.dumps({"is_first_turn": True, "user_message": "  "}), self.port)
        self.assertEqual((rc, out), (0, ""))

    def test_empty_context_prints_nothing(self):
        _Stub.reply = {"context": ""}
        rc, out, _ = run_hook(PAYLOAD, self.port)
        self.assertEqual((rc, out), (0, ""))

    def test_server_down_prints_nothing_exit_0(self):
        rc, out, _ = run_hook(PAYLOAD, 1)  # nothing listens on port 1
        self.assertEqual((rc, out), (0, ""))

    def test_slow_server_times_out_silently(self):
        _Stub.delay = 3.0
        t = time.time()
        rc, out, _ = run_hook(PAYLOAD, self.port, LIBRARY_HOOK_TIMEOUT="1")
        self.assertEqual((rc, out), (0, ""))
        self.assertLess(time.time() - t, 2.8)

    def test_garbage_payload_prints_nothing_exit_0(self):
        for bad in ("", "not json", "[]", '{"user_message": "x"}'):
            rc, out, _ = run_hook(bad, self.port)
            self.assertEqual((rc, out), (0, ""), bad)

    def test_long_message_is_truncated_and_url_encoded(self):
        msg = "garlic & beds? " * 100
        run_hook(json.dumps({"is_first_turn": True, "user_message": msg}), self.port)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(_Stub.seen[0]).query)["q"][0]
        self.assertLessEqual(len(q), 500)
        self.assertTrue(q.startswith("garlic & beds?"))

    def test_script_talks_to_loopback_only(self):
        with open(HOOK, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("127.0.0.1", text)
        self.assertNotIn("0.0.0.0", text)
        self.assertNotIn("localhost", text)


if __name__ == "__main__":
    unittest.main()
