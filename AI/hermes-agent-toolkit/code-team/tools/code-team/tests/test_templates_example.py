"""The four unfilled templates are rejected; the invented example passes, covers every decision and is invented."""

import glob
import os
import re
import unittest

from .helpers import TOOLS, check, read

TEMPLATES = os.path.join(TOOLS, "templates")
EXAMPLE = os.path.join(TOOLS, "example")
KINDS = ("recon", "build", "verdict", "gate")


class Templates(unittest.TestCase):
    def test_each_unfilled_template_is_rejected_with_as_and_is_a_usage_error_without(self):
        for k in KINDS:
            with self.subTest(kind=k):
                p = os.path.join(TEMPLATES, k + ".md")
                rc, out, _ = check("--as", k, p)
                self.assertEqual(rc, 1, out)
                self.assertIn("FAIL", out)
                self.assertTrue(out.rstrip().endswith("RESULT: INVALID"))
                self.assertEqual(check(p)[0], 2)

    def test_each_template_has_a_title_line_for_its_kind(self):
        for k in KINDS:
            self.assertTrue(read(os.path.join(TEMPLATES, k + ".md")).startswith("# " + k.upper() + " "))

    def test_a_template_filled_in_by_hand_passes(self):
        # the example records are the templates filled in: same headings and field names
        for k in KINDS:
            with self.subTest(kind=k):
                tpl = read(os.path.join(TEMPLATES, k + ".md"))
                ex = read(sorted(glob.glob(os.path.join(EXAMPLE, "*-" + k.upper() + ".md")))[0])
                heads = lambda t: re.findall(r"^## (.+)$", t, re.M)
                self.assertTrue(set(heads(tpl)) <= set(heads(ex)) | {"Findings"}, (heads(tpl), heads(ex)))


class Example(unittest.TestCase):
    def test_every_example_record_passes_alone(self):
        files = sorted(glob.glob(os.path.join(EXAMPLE, "*-*.md")))
        self.assertGreaterEqual(len(files), 12)
        rc, out, _ = check(*files)
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.rstrip().endswith("RESULT: VALID"))

    def test_the_example_chain_cross_checks_with_dir(self):
        rc, out, _ = check("--dir", EXAMPLE)
        self.assertEqual(rc, 0, out)

    def test_the_example_holds_every_kind_and_every_decision(self):
        for k in KINDS:
            self.assertTrue(glob.glob(os.path.join(EXAMPLE, "*-" + k.upper() + ".md")), k)
        verdicts = "".join(read(p) for p in glob.glob(os.path.join(EXAMPLE, "*-VERDICT.md")))
        gates = "".join(read(p) for p in glob.glob(os.path.join(EXAMPLE, "*-GATE.md")))
        for word in ("SHIP", "FIX", "ESCALATE"):
            self.assertIn("Verdict: " + word, verdicts)
            self.assertIn("Decision: " + word, gates)
        self.assertIn("Fix round: 2", gates)

    def test_the_second_fix_round_and_the_escalation_sit_at_round_2(self):
        for p in glob.glob(os.path.join(EXAMPLE, "*-GATE.md")):
            t = read(p)
            if "Decision: ESCALATE" in t:
                self.assertIn("Fix round: 2", t)

    def test_the_example_is_invented_no_real_looking_data(self):
        for p in glob.glob(os.path.join(EXAMPLE, "*")):
            t = read(p)
            self.assertNotRegex(t, r"/home/|/Users/|@[A-Za-z0-9-]+\.[a-z]{2,}|\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", p)


if __name__ == "__main__":
    unittest.main()
