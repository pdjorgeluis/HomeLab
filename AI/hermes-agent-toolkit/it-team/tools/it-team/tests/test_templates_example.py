"""The unfilled templates are rejected on purpose; the invented example passes; both stay invented."""

import glob
import os
import re
import unittest

from .helpers import TOOLS, check, read, rules

T = os.path.join(TOOLS, "templates")
E = os.path.join(TOOLS, "example")


class Templates(unittest.TestCase):
    def test_plan_template_fails_when_forced_as_a_plan(self):
        rc, out, _ = check("--as", "plan", os.path.join(T, "plan.md"))
        self.assertEqual(rc, 1)
        self.assertIn("FAIL", out)
        self.assertTrue({"P2", "P5", "P6"} <= rules(out), out)

    def test_apply_template_fails_when_forced_as_an_apply(self):
        rc, out, _ = check("--as", "apply", os.path.join(T, "apply.md"))
        self.assertEqual(rc, 1)
        self.assertIn("FAIL", out)
        self.assertTrue({"A2", "A3"} <= rules(out), out)

    def test_templates_without_as_are_a_usage_error(self):
        for name in ("plan.md", "apply.md"):
            with self.subTest(name):
                self.assertEqual(check(os.path.join(T, name))[0], 2)

    def test_every_template_names_every_rule_field(self):
        plan, apply = read(os.path.join(T, "plan.md")), read(os.path.join(T, "apply.md"))
        for f in ("Tier:", "Executor:", "Window:", "Management path:", "Management-path pair:", "Console access:", "Approval:",
                  "## Objective", "## Restore point", "## Blast radius", "## Backout", "## Verification", "## Steps", "## Reviews"):
            self.assertIn(f, plan, f)
        for f in ("Plan:", "Tier:", "Executed by:", "Restore point:", "## Executed", "## Post-state", "## Live re-check", "## Deviations"):
            self.assertIn(f, apply, f)

    def test_a_filled_copy_of_each_template_passes(self):
        # Guards against a template whose own shape can never be satisfied.
        from .helpers import mkd, write
        d = mkd()
        text = read(os.path.join(T, "plan.md"))
        text = re.sub(r"<!--.*?-->\n", "", text, flags=re.S)
        for old, new in (("T1 | T2 | T3 (write exactly one; when unsure, round up)", "T1"), ("yes | no (write exactly one)", "no")):
            text = text.replace("Tier: " + old, "Tier: " + new).replace("Management path: " + old, "Management path: " + new)
        text = text.replace("Management-path pair: yes | no (write exactly one)", "Management-path pair: no")
        text = text.replace("1. <one action on one system>", "1. Do the thing.")
        p = write(os.path.join(d, "x-PLAN.md"), text)
        rc, out, _ = check(p)
        self.assertEqual(rc, 0, out)


class Example(unittest.TestCase):
    def test_example_has_the_three_stories(self):
        names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(E, "*-PLAN.md")) + glob.glob(os.path.join(E, "*-APPLY.md")))
        self.assertEqual(len([n for n in names if n.endswith("-PLAN.md")]), 3)
        self.assertEqual(len([n for n in names if n.endswith("-APPLY.md")]), 2)

    def test_every_example_record_passes(self):
        files = sorted(glob.glob(os.path.join(E, "*-PLAN.md")) + glob.glob(os.path.join(E, "*-APPLY.md")))
        rc, out, err = check(*files)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(out.count("OK "), 5)
        self.assertIn("RESULT: VALID", out)

    def test_the_t3_plan_is_for_a_human_with_no_apply(self):
        t3 = [p for p in glob.glob(os.path.join(E, "*-PLAN.md")) if "Tier: T3" in read(p)]
        self.assertEqual(len(t3), 1)
        self.assertIn("Executor: human", read(t3[0]))
        self.assertFalse(os.path.exists(t3[0].replace("-PLAN.md", "-APPLY.md")))

    def test_the_t2_plan_carries_the_management_path_note(self):
        t2 = [p for p in glob.glob(os.path.join(E, "*-PLAN.md")) if "Tier: T2" in read(p)]
        self.assertEqual(len(t2), 1)
        text = read(t2[0])
        self.assertIn("Management path: yes", text)
        self.assertIn("Management-path pair: yes", text)
        self.assertIn("Console access:", text)

    def test_example_addresses_are_documentation_range_only(self):
        for p in glob.glob(os.path.join(E, "*")):
            for ip in re.findall(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", read(p)):
                self.assertTrue(ip.startswith("192.0.2."), (p, ip))

    def test_example_uses_only_fake_domains(self):
        for p in glob.glob(os.path.join(E, "*")):
            for dom in re.findall(r"\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|io|lan|local|home|dev)\b", read(p)):
                self.assertTrue(dom.endswith("example.com"), (p, dom))


if __name__ == "__main__":
    unittest.main()
