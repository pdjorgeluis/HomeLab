"""data/: the scrubbed measurement files are intact and carry no profile name, session id or home path."""

import json
import os
import re
import unittest

from .helpers import REPO, read_text

DATA = os.path.join(REPO, "data")
NAMES = ["m1_hermes_mcp_test.txt", "m1_tools.json", "m2_source_reading.md", "m3_probe.json",
         "m3_run1_usage.json", "m3_run2_usage.json", "m3_run3_usage.json", "m3_run4_usage.json",
         "m3_run5_usage.json"]


class Data(unittest.TestCase):
    def test_the_expected_files_are_there(self):
        self.assertEqual(sorted(n for n in os.listdir(DATA) if n != "README.md"), sorted(NAMES))

    def test_json_files_parse(self):
        for n in NAMES:
            if n.endswith(".json"):
                json.loads(read_text(os.path.join(DATA, n)))

    def test_no_home_path_no_profile_flag_value_no_real_session_id(self):
        for n in NAMES:
            text = read_text(os.path.join(DATA, n))
            self.assertNotIn("/home/", text, n)
            self.assertNotIn("~/", text, n)
            self.assertIsNone(re.search(r"-p (?!<profile>)[A-Za-z]", text), n)
            for m in re.finditer(r'"session_id": "([^"]*)"', text):
                self.assertEqual(m.group(1), "<session>", n)

    def test_m1_totals_match_the_published_figures(self):
        d = json.loads(read_text(os.path.join(DATA, "m1_tools.json")))
        servers = d["servers"]
        self.assertEqual(sum(s["tool_count"] for s in servers.values()), 114)
        self.assertEqual(sum(s["total_chars"] for s in servers.values()), 113394)
        self.assertEqual(servers["github"]["total_chars"], 49905)
        self.assertTrue(d["estimator"].startswith("tokens ~ ceil(characters / 4)"))

    def test_m3_first_call_inputs(self):
        d = json.loads(read_text(os.path.join(DATA, "m3_probe.json")))
        self.assertEqual([r["input_tokens"] for r in d["runs"]], [12113, 7596, 9043, 12113, 13074])


if __name__ == "__main__":
    unittest.main()
