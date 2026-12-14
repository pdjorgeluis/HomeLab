"""One test per APPLY rule id (A1 to A6) and the cross-check against a plan in the same checked set."""

import os
import shutil
import unittest

from .helpers import BAD, BAD_PAIRS, GOOD, check, mkd, mutated, read, rules, write

A = "T1-minimal-APPLY.md"


def only(tc, path, rule, *extra):
    rc, out, err = check(path, *extra)
    tc.assertEqual(rc, 1, out + err)
    tc.assertEqual(rules(out), {rule}, out)
    return out


class ApplyRules(unittest.TestCase):
    def test_good_apply_is_valid(self):
        rc, out, err = check(os.path.join(GOOD, A))
        self.assertEqual(rc, 0, out + err)
        self.assertIn("RESULT: VALID", out)

    def test_A1_first_line_is_apply(self):
        only(self, os.path.join(BAD, "A1-APPLY.md"), "A1")
        only(self, mutated(A, "# APPLY", "# Apply"), "A1")

    def test_A1_a_title_after_apply_is_fine_and_so_is_none(self):
        rc, out, _ = check(mutated(A, "# APPLY Add one invented DNS rewrite", "# APPLY"))
        self.assertEqual(rc, 0, out)

    def test_A2_plan_line_names_a_plan_file(self):
        only(self, os.path.join(BAD, "A2-APPLY.md"), "A2")
        only(self, mutated(A, "Plan: T1-minimal-PLAN.md\n", ""), "A2")
        only(self, mutated(A, "T1-minimal-PLAN.md", "T1-minimal-APPLY.md"), "A2")
        only(self, mutated(A, "T1-minimal-PLAN.md", "-PLAN.md"), "A2")

    def test_A2_a_link_a_backtick_and_a_path_are_read(self):
        for ref in ("`runbooks/net/2026-12-01-x-PLAN.md`", "[the plan](2026-12-01-x-PLAN.md)", "runbooks/net/2026-12-01-x-PLAN.md (approved)"):
            with self.subTest(ref):
                rc, out, _ = check(mutated(A, "T1-minimal-PLAN.md", ref))
                self.assertEqual(rc, 0, out)

    def test_A3_tier_and_executed_by_lines(self):
        only(self, os.path.join(BAD, "A3-APPLY.md"), "A3")
        only(self, mutated(A, "Tier: T1\n", ""), "A3")
        only(self, mutated(A, "Tier: T1", "Tier: T9"), "A3")
        only(self, mutated(A, "Executed by: operator-example", "Executed by:"), "A3")

    def test_A3_an_apply_that_says_tier_t3_must_say_executed_by_human(self):
        only(self, mutated(A, "Tier: T1", "Tier: T3"), "A3")
        rc, out, _ = check(mutated(A, "Tier: T1\nExecuted by: operator-example", "Tier: T3\nExecuted by: human"))
        self.assertEqual(rc, 0, out)

    def test_A3_cross_check_by_dir_tier_mismatch(self):
        rc, out, err = check("--dir", os.path.join(BAD_PAIRS, "A3-tier-mismatch"))
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(rules(out), {"A3"}, out)
        self.assertIn("OK ", out)                       # the plan itself is fine
        self.assertIn("tier T1 here but", out)

    def test_A3_t3_plan_with_executed_by_agent_prints_A3(self):
        rc, out, err = check("--dir", os.path.join(BAD_PAIRS, "A3-t3-agent"))
        self.assertEqual(rc, 1, out + err)
        self.assertIn(": A3:", out)
        self.assertEqual(rules(out), {"A3"}, out)

    def test_A3_the_cross_check_also_runs_for_files_named_on_the_command_line(self):
        d = os.path.join(BAD_PAIRS, "A3-tier-mismatch")
        rc, out, _ = check(os.path.join(d, "2026-12-01-pair-PLAN.md"), os.path.join(d, "2026-12-01-pair-APPLY.md"))
        self.assertEqual((rc, rules(out)), (1, {"A3"}), out)

    def test_A3_an_apply_whose_plan_is_not_in_the_set_is_not_cross_checked(self):
        d = os.path.join(BAD_PAIRS, "A3-tier-mismatch")
        rc, out, _ = check(os.path.join(d, "2026-12-01-pair-APPLY.md"))
        self.assertEqual(rc, 0, out)

    def test_A3_a_matching_pair_passes(self):
        d = mkd()
        shutil.copy(os.path.join(GOOD, "T1-minimal-PLAN.md"), d)
        shutil.copy(os.path.join(GOOD, A), d)
        rc, out, _ = check("--dir", d)
        self.assertEqual(rc, 0, out)
        self.assertEqual(out.count("OK "), 2)

    def test_A3_plan_named_by_folder_path_is_found_below_dir(self):
        d = mkd()
        write(os.path.join(d, "net", "x-PLAN.md"), read(os.path.join(GOOD, "T2-approved-PLAN.md")))
        write(os.path.join(d, "net", "x-APPLY.md"), read(os.path.join(GOOD, A)).replace("T1-minimal-PLAN.md", "net/x-PLAN.md"))
        rc, out, _ = check("--dir", d)
        self.assertEqual((rc, rules(out)), (1, {"A3"}), out)

    def test_A4_four_headings(self):
        only(self, os.path.join(BAD, "A4-APPLY.md"), "A4")
        for h in ("Executed", "Post-state", "Live re-check", "Deviations"):
            with self.subTest(h):
                out = only(self, mutated(A, "## " + h, "**" + h + "**"), "A4")
                self.assertIn(h, out)

    def test_A4_post_state_may_be_spelled_with_a_space_but_live_recheck_is_not_live_re_check(self):
        rc, out, _ = check(mutated(A, "## Post-state", "## Post state"))
        self.assertEqual(rc, 0, out)
        out = only(self, mutated(A, "## Live re-check", "## Live recheck"), "A4")
        self.assertIn("Live re-check", out)

    def test_A5_executed_section_needs_a_result_or_arrow_item(self):
        only(self, os.path.join(BAD, "A5-APPLY.md"), "A5")
        rc, out, _ = check(mutated(A, "- Added the rewrite -> result: accepted.\n- Queried the name -> result: answer matches.", "1. Added the rewrite; the result was accepted."))
        self.assertEqual(rc, 0, out)
        rc, out, _ = check(mutated(A, "- Added the rewrite -> result: accepted.\n- Queried the name -> result: answer matches.", "- Added the rewrite -> accepted."))
        self.assertEqual(rc, 0, out)

    def test_A5_prose_is_not_a_list_item(self):
        only(self, mutated(A, "- Added the rewrite -> result: accepted.\n- Queried the name -> result: answer matches.", "Added the rewrite -> result: accepted."), "A5")

    def test_A5_a_result_in_another_section_does_not_count(self):
        only(self, mutated(A, "- Added the rewrite -> result: accepted.\n- Queried the name -> result: answer matches.", "- Did it.\n\n## Notes\n- result: fine"), "A5")

    def test_A6_restore_point_line_with_a_value(self):
        only(self, os.path.join(BAD, "A6-APPLY.md"), "A6")
        only(self, mutated(A, "Restore point: Export of the invented DNS filter settings, taken before the change.\n", ""), "A6")


if __name__ == "__main__":
    unittest.main()
