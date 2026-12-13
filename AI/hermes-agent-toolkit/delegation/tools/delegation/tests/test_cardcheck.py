"""Tests for cardcheck.py: one bad fixture and one test per rule, plus edge cases."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
CHECKER = os.path.join(TOOL, "cardcheck.py")
FIX = os.path.join(HERE, "fixtures")
EXAMPLE = os.path.join(TOOL, "example")
TEMPLATES = os.path.join(TOOL, "templates")


def run(kind, *paths):
    env = {"HOME": tempfile.mkdtemp(prefix="dg-home-"), "PATH": "/usr/bin:/bin",
           "LANG": "C.UTF-8"}
    args = [sys.executable, "-I", "-B", CHECKER]
    if kind:
        args += ["--kind", kind]
    p = subprocess.run(args + list(paths), capture_output=True, timeout=60, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def fixture(name):
    return os.path.join(FIX, name)


class RuleTests(unittest.TestCase):
    def assertFails(self, kind, path, rule):
        rc, out, err = run(kind, path)
        self.assertEqual(rc, 1, (out, err))
        self.assertIn(f": {rule}: ", out)
        self.assertTrue(out.splitlines()[-1] == "RESULT: INVALID", out)
        return out

    def test_D1_title_must_be_a_hash_heading_with_text(self):
        self.assertFails("card", fixture("bad_D1.md"), "D1")

    def test_D2_execution_value_must_be_valid(self):
        out = self.assertFails("card", fixture("bad_D2.md"), "D2")
        self.assertIn("bad_D2.md:3: D2: ", out)

    def test_D3_round_must_be_a_positive_integer(self):
        self.assertFails("card", fixture("bad_D3.md"), "D3")

    def test_D4_required_section_must_exist(self):
        out = self.assertFails("card", fixture("bad_D4.md"), "D4")
        self.assertIn("Goal", out)

    def test_D5_acceptance_block_needs_expected(self):
        self.assertFails("card", fixture("bad_D5.md"), "D5")

    def test_G1_decision_must_name_ship_fix_and_escalate(self):
        out = self.assertFails("gate", fixture("bad_G1.md"), "G1")
        self.assertIn("escalate", out)


class EdgeTests(unittest.TestCase):
    def test_empty_file_is_invalid_rc1(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "empty.md")
        open(p, "w").close()
        rc, out, _ = run("card", p)
        self.assertEqual(rc, 1)
        self.assertIn("RESULT: INVALID", out)

    def test_directory_is_rc2(self):
        rc, out, err = run("card", tempfile.mkdtemp())
        self.assertEqual(rc, 2)
        self.assertIn("directory", err)

    def test_missing_path_is_rc2(self):
        rc, out, err = run("card", "/nonexistent")
        self.assertEqual(rc, 2)

    def test_non_utf8_is_rc2(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "bad.md")
        with open(p, "wb") as f:
            f.write(b"# t\n\xff\xfe\n")
        rc, out, err = run("card", p)
        self.assertEqual(rc, 2)
        self.assertIn("UTF-8", err)

    def test_no_path_is_usage_error_rc2(self):
        rc, out, err = run("card")
        self.assertEqual(rc, 2)

    def test_missing_kind_is_usage_error_rc2(self):
        rc, out, err = run(None, fixture("bad_D1.md"))
        self.assertEqual(rc, 2)

    def test_unreadable_input_wins_over_invalid(self):
        rc, _, _ = run("card", fixture("bad_D1.md"), "/nonexistent")
        self.assertEqual(rc, 2)

    def test_lane_text_empty_fails_D2(self):
        rc, out, _ = run("card", fixture("bad_D2.md"))
        self.assertEqual(rc, 1)
        self.assertIn("lane", out)

    def test_solo_with_lane_fails_D2(self):
        rc, out, _ = run("card", fixture("edge_solo_lane.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D2: ", out)

    def test_two_execution_lines_fail_D2(self):
        rc, out, _ = run("card", fixture("edge_two_execution.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D2: ", out)

    def test_html_comment_hides_a_required_section(self):
        rc, out, _ = run("card", fixture("edge_comment_hides_section.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D4: ", out)
        self.assertIn("Goal", out)

    def test_acceptance_block_without_expected_fails_D5(self):
        rc, out, _ = run("card", fixture("edge_no_expected.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D5: ", out)

    def test_every_fenced_block_needs_its_own_expected(self):
        rc, out, _ = run("card", fixture("edge_second_block_no_expected.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D5: ", out)

    def test_comment_before_title_is_ignored(self):
        rc, out, _ = run("card", fixture("edge_comment_before_title.md"))
        self.assertEqual(rc, 0, out)

    def test_heading_inside_a_fence_is_not_a_section(self):
        rc, out, _ = run("card", fixture("edge_heading_in_fence.md"))
        self.assertEqual(rc, 1)
        self.assertIn(": D4: ", out)

    def test_checker_does_not_write_anything(self):
        before = sorted(os.listdir(FIX))
        run("card", fixture("bad_D1.md"))
        self.assertEqual(before, sorted(os.listdir(FIX)))

    def test_multiple_files_report_each(self):
        rc, out, _ = run("card", os.path.join(EXAMPLE, "card-solo.md"), fixture("bad_D3.md"))
        self.assertEqual(rc, 1)
        self.assertIn("PASS ", out)
        self.assertIn(": D3: ", out)


class TemplateAndExampleTests(unittest.TestCase):
    def test_unfilled_card_template_is_rejected(self):
        rc, out, _ = run("card", os.path.join(TEMPLATES, "card.md"))
        self.assertEqual(rc, 1, out)

    def test_unfilled_gate_template_is_rejected(self):
        rc, out, _ = run("gate", os.path.join(TEMPLATES, "gate.md"))
        self.assertEqual(rc, 1, out)

    def test_example_cards_pass(self):
        for name in sorted(os.listdir(EXAMPLE)):
            if name.startswith("card-"):
                rc, out, _ = run("card", os.path.join(EXAMPLE, name))
                self.assertEqual(rc, 0, (name, out))
                self.assertEqual(out.splitlines()[-1], "RESULT: OK")

    def test_example_gate_passes(self):
        rc, out, _ = run("gate", os.path.join(EXAMPLE, "gate.md"))
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.splitlines()[-1], "RESULT: OK")

    def test_gate_header_needs_no_execution_line(self):
        rc, out, _ = run("gate", os.path.join(EXAMPLE, "gate.md"))
        self.assertNotIn("Execution", out)


if __name__ == "__main__":
    unittest.main()
