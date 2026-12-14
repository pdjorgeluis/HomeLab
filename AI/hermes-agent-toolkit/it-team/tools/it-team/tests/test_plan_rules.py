"""One test per PLAN rule id (P1 to P9): its bad fixture prints exactly that rule; edge cases beside it."""

import os
import unittest

from .helpers import BAD, GOOD, check, mutated, rules, write, mkd, read

T1 = "T1-minimal-PLAN.md"
T2P = "T2-pair-PLAN.md"


def only(tc, path, rule):
    rc, out, err = check(path)
    tc.assertEqual(rc, 1, out + err)
    tc.assertEqual(rules(out), {rule}, out)
    tc.assertIn("RESULT: INVALID", out)
    return out


class GoodPlans(unittest.TestCase):
    def test_every_good_plan_is_valid(self):
        for name in sorted(os.listdir(GOOD)):
            if name.endswith("-PLAN.md"):
                with self.subTest(name):
                    rc, out, err = check(os.path.join(GOOD, name))
                    self.assertEqual(rc, 0, out + err)
                    self.assertIn("OK ", out)
                    self.assertIn("RESULT: VALID", out)


class PlanRules(unittest.TestCase):
    def test_P1_first_line_is_plan_and_a_title(self):
        only(self, os.path.join(BAD, "P1-PLAN.md"), "P1")

    def test_P1_other_first_line_and_no_title(self):
        only(self, mutated(T1, "# PLAN Add", "# Plan: Add"), "P1")
        only(self, mutated(T1, "# PLAN Add one invented DNS rewrite", "# PLAN -"), "P1")
        only(self, mutated(T1, "# PLAN", "\n# PLAN"), "P1")          # a blank first line

    def test_P1_colon_and_dash_separators_are_fine(self):
        for first in ("# PLAN: Add a rewrite", "# PLAN - Add a rewrite"):
            rc, out, _ = check(mutated(T1, "# PLAN Add one invented DNS rewrite", first))
            self.assertEqual(rc, 0, out)

    def test_P2_tier_line_is_exactly_t1_t2_or_t3(self):
        only(self, os.path.join(BAD, "P2-PLAN.md"), "P2")
        only(self, mutated(T1, "Tier: T1\n", ""), "P2")
        only(self, mutated(T1, "Tier: T1", "Tier: T1 | T2 | T3"), "P2")
        only(self, mutated(T1, "Tier: T1", "Tier: T0"), "P2")

    def test_P3_each_of_six_headings_is_required(self):
        only(self, os.path.join(BAD, "P3-PLAN.md"), "P3")
        for h in ("Objective", "Restore point", "Blast radius", "Backout", "Verification"):
            with self.subTest(h):
                out = only(self, mutated(T1, "## " + h + "\n", "**" + h + "**\n"), "P3")
                self.assertIn(h, out)
        only(self, mutated(T1, "## Steps", "**Steps**"), "P3")

    def test_P3_headings_match_at_any_level_and_in_any_case(self):
        text = read(os.path.join(GOOD, T1)).replace("## Objective", "#### OBJECTIVE and scope").replace("## Backout", "# Backout plan")
        rc, out, _ = check(write(os.path.join(mkd(), T1), text))
        self.assertEqual(rc, 0, out)

    def test_P3_a_backout_steps_heading_is_not_the_steps_heading(self):
        text = read(os.path.join(GOOD, T1)).replace("## Steps", "## Backout steps")
        rc, out, _ = check(write(os.path.join(mkd(), T1), text))
        self.assertEqual(rc, 1)
        self.assertIn("P3", rules(out))

    def test_P3_fenced_lines_are_not_headings(self):
        text = read(os.path.join(GOOD, T1)).replace("## Verification\n", "```\n## Verification\n```\n")
        rc, out, _ = check(write(os.path.join(mkd(), T1), text))
        self.assertEqual(rules(out), {"P3"})

    def test_P4_steps_needs_a_numbered_item(self):
        only(self, os.path.join(BAD, "P4-PLAN.md"), "P4")
        only(self, mutated(T1, "1. Add the rewrite on the invented DNS filter.\n2. Query it.\n", ""), "P4")

    def test_P4_numbered_item_in_another_section_does_not_count(self):
        text = read(os.path.join(GOOD, T1)).replace("1. Add the rewrite on the invented DNS filter.\n2. Query it.", "- bullets only")
        text += "\n## Verification extra\n1. a numbered item in the wrong section\n"
        rc, out, _ = check(write(os.path.join(mkd(), T1), text))
        self.assertEqual(rules(out), {"P4"})

    def test_P4_parenthesis_numbering_is_accepted(self):
        rc, out, _ = check(mutated(T1, "1. Add the rewrite", "1) Add the rewrite"))
        self.assertEqual(rc, 0, out)

    def test_P5_management_path_yes_needs_t3_or_console_access(self):
        only(self, os.path.join(BAD, "P5-PLAN.md"), "P5")
        only(self, mutated(T1, "Management path: no\n", ""), "P5")
        only(self, mutated(T1, "Management path: no", "Management path: maybe"), "P5")

    def test_P5_console_access_or_tier_t3_satisfies_it(self):
        rc, out, _ = check(mutated(T1, "Management path: no", "Management path: yes\nConsole access: serial console of the invented hypervisor"))
        self.assertEqual(rc, 0, out)
        only(self, mutated(T1, "Management path: no", "Management path: yes\nConsole access:"), "P5")   # empty value
        text = read(os.path.join(GOOD, "T3-human-PLAN.md"))
        self.assertIn("Management path: yes", text)
        rc, out, _ = check(os.path.join(GOOD, "T3-human-PLAN.md"))
        self.assertEqual(rc, 0, out)

    def test_P6_pair_yes_needs_t2_or_t3_and_four_reviews(self):
        only(self, os.path.join(BAD, "P6-PLAN.md"), "P6")
        only(self, mutated(T1, "Management-path pair: no\n", ""), "P6")

    def test_P6_pair_yes_on_a_t1_plan_fails(self):
        out = only(self, mutated(T1, "Management-path pair: no", "Management-path pair: yes\n\n## Reviews\n1. a\n2. b\n3. c\n4. d"), "P6")
        self.assertIn("T2", out)

    def test_P6_missing_reviews_heading_fails(self):
        text = read(os.path.join(GOOD, T2P)).replace("## Reviews", "## Sign-offs")
        rc, out, _ = check(write(os.path.join(mkd(), T2P), text))
        self.assertEqual(rules(out), {"P6"})

    def test_P6_four_numbered_reviews_pass(self):
        rc, out, _ = check(os.path.join(GOOD, T2P))
        self.assertEqual(rc, 0, out)

    def test_P7_t2_and_t3_carry_an_approval_line(self):
        only(self, os.path.join(BAD, "P7-PLAN.md"), "P7")
        only(self, mutated("T2-approved-PLAN.md", "Approval: granted by Example Human 2026-12-01", "Approval: yes please"), "P7")

    def test_P7_pending_and_granted_by_name_and_date(self):
        for ok in ("pending", "pending until the human reads it", "granted by Example Human 2026-12-01", "granted by J. Doe, 2026-02-28"):
            with self.subTest(ok):
                rc, out, _ = check(mutated("T2-approved-PLAN.md", "granted by Example Human 2026-12-01", ok))
                self.assertEqual(rc, 0, out)
        for bad in ("granted by 2026-12-01", "granted by Example Human", "granted by Example Human 2026-13-45",
                    "granted by Example Human 12/01/2026", "granted Example Human 2026-12-01", "approved"):
            with self.subTest(bad):
                only(self, mutated("T2-approved-PLAN.md", "granted by Example Human 2026-12-01", bad), "P7")

    def test_P7_t1_needs_no_approval_line(self):
        self.assertNotIn("Approval:", read(os.path.join(GOOD, T1)))
        rc, out, _ = check(os.path.join(GOOD, T1))
        self.assertEqual(rc, 0, out)

    def test_P7_t3_needs_approval_too(self):
        only(self, mutated("T3-human-PLAN.md", "Approval: granted by Example Human 2026-12-01\n", ""), "P7")

    def test_P8_executor_line_is_required_and_t3_means_human(self):
        only(self, os.path.join(BAD, "P8-PLAN.md"), "P8")
        only(self, mutated(T1, "Executor: operator-example\n", ""), "P8")
        only(self, mutated(T1, "Executor: operator-example", "Executor:"), "P8")

    def test_P8_t3_with_agent_executor_prints_p8_not_anything_else(self):
        out = only(self, mutated("T3-human-PLAN.md", "Executor: human", "Executor: agent"), "P8")
        self.assertIn("human", out)

    def test_P9_window_line_with_a_value(self):
        only(self, os.path.join(BAD, "P9-PLAN.md"), "P9")
        only(self, mutated(T1, "Window: any weekday, outside the quiet hours the human named\n", ""), "P9")

    def test_fields_inside_a_code_fence_do_not_count(self):
        text = read(os.path.join(GOOD, T1)).replace("Window: any weekday, outside the quiet hours the human named\n", "")
        text += "\n```\nWindow: inside a fence\n```\n"
        rc, out, _ = check(write(os.path.join(mkd(), T1), text))
        self.assertEqual(rules(out), {"P9"})

    def test_bold_field_names_and_list_markers_are_read(self):
        rc, out, _ = check(mutated(T1, "Tier: T1", "- **Tier:** T1"))
        self.assertEqual(rc, 0, out)
        rc, out, _ = check(mutated(T1, "Tier: T1", "**Tier**: T1"))
        self.assertEqual(rc, 0, out)

    def test_fail_lines_never_echo_the_file_content(self):
        rc, out, err = check(os.path.join(BAD, "P2-PLAN.md"))
        self.assertNotIn("Make one invented name resolve", out + err)


if __name__ == "__main__":
    unittest.main()
