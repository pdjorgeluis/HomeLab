"""One test per rule id: its bad fixture exits 1 and prints that rule only; plus the shape-versus-truth tests."""

import glob
import os
import unittest

from .helpers import BAD, BAD_PAIRS, GOOD, check, mkd, mutated, read, rules, write

KIND = {"R": "RECON", "B": "BUILD", "V": "VERDICT", "G": "GATE", "S": "BUILD"}
SINGLE = "R1 R2 R3 R4 R5 B1 B2 B3 B4 B5 B6 V1 V2 V3 V4 V5 G1 G2 G3 G4 G5 G6 S1".split()
PAIRS = {"V6": "V6-same-person", "G7": "G7-ship-over-fix", "V3": "V3-missing-build", "G3": "G3-missing-verdict"}


def _make(rule):
    def test(self):
        found = sorted(glob.glob(os.path.join(BAD, rule + "-*.md")))
        self.assertTrue(found, f"no bad fixture for {rule}")
        for path in found:
            with self.subTest(path=os.path.basename(path)):
                rc, out, _ = check(path)
                self.assertEqual((rc, rules(out)), (1, {rule}), out)
                self.assertTrue(out.rstrip().endswith("RESULT: INVALID"), out)
    return test


class EveryRule(unittest.TestCase):
    pass


for _r in SINGLE:
    setattr(EveryRule, f"test_{_r}_bad_fixture_prints_only_{_r}", _make(_r))


class Pairs(unittest.TestCase):
    def test_V6_a_verifier_equal_to_the_builder_prints_V6(self):
        rc, out, _ = check("--dir", os.path.join(BAD_PAIRS, PAIRS["V6"]))
        self.assertEqual((rc, rules(out)), (1, {"V6"}), out)

    def test_V6_needs_the_build_in_the_set(self):
        # the verdict alone, with the same verifier name: nothing to compare with, so no V6
        d = os.path.join(BAD_PAIRS, PAIRS["V6"])
        rc, out, _ = check(os.path.join(d, "2026-12-01-pair-VERDICT.md"))
        self.assertEqual(rc, 0, out)

    def test_V6_ignores_case_and_spaces(self):
        d = mkd("ct-v6-")
        src = os.path.join(BAD_PAIRS, PAIRS["V6"])
        write(os.path.join(d, "a-BUILD.md"), read(os.path.join(src, "2026-12-01-pair-BUILD.md")))
        write(os.path.join(d, "a-VERDICT.md"), read(os.path.join(src, "2026-12-01-pair-VERDICT.md"))
              .replace("2026-12-01-pair-BUILD.md", "a-BUILD.md").replace("builder-a", "  Builder-A "))
        rc, out, _ = check("--dir", d)
        self.assertEqual(rules(out), {"V6"}, out)

    def test_G7_a_SHIP_gate_over_a_FIX_verdict_prints_G7(self):
        rc, out, _ = check("--dir", os.path.join(BAD_PAIRS, PAIRS["G7"]))
        self.assertEqual((rc, rules(out)), (1, {"G7"}), out)

    def test_G7_an_ESCALATE_gate_over_a_FIX_verdict_is_fine(self):
        d = mkd("ct-g7-")
        src = os.path.join(BAD_PAIRS, PAIRS["G7"])
        for n in os.listdir(src):
            t = read(os.path.join(src, n))
            write(os.path.join(d, n), t.replace("Decision: SHIP", "Decision: ESCALATE") if n.endswith("GATE.md") else t)
        rc, out, _ = check("--dir", d)
        self.assertEqual(rc, 0, out)

    def test_V3_with_dir_a_build_that_is_not_in_the_set_prints_V3(self):
        rc, out, _ = check("--dir", os.path.join(BAD_PAIRS, PAIRS["V3"]))
        self.assertEqual((rc, rules(out)), (1, {"V3"}), out)

    def test_G3_with_dir_a_verdict_that_is_not_in_the_set_prints_G3(self):
        rc, out, _ = check("--dir", os.path.join(BAD_PAIRS, PAIRS["G3"]))
        self.assertEqual((rc, rules(out)), (1, {"G3"}), out)


class GateRounds(unittest.TestCase):
    def _gate(self, word, rnd):
        p = mutated("T1-minimal-GATE.md", "Fix round: 0", "Fix round: " + rnd)
        write(p, read(p).replace("Decision: SHIP", "Decision: " + word))
        return check(p)

    def test_G5_fix_below_round_2_is_allowed(self):
        for rnd in ("0", "1"):
            with self.subTest(rnd=rnd):
                rc, out, _ = self._gate("FIX", rnd)
                self.assertEqual(rc, 0, out)

    def test_G5_at_round_2_ship_and_escalate_stand(self):
        for word in ("SHIP", "ESCALATE"):
            with self.subTest(word=word):
                rc, out, _ = self._gate(word, "2")
                self.assertEqual(rc, 0, out)

    def test_G5_fix_at_round_2_prints_G5(self):
        rc, out, _ = self._gate("FIX", "2")
        self.assertEqual((rc, rules(out)), (1, {"G5"}), out)


class ShapeNotTruth(unittest.TestCase):
    def test_a_well_formed_but_false_verdict_passes(self):
        rc, out, _ = check(os.path.join(GOOD, "F1-false-claim-VERDICT.md"))
        self.assertEqual(rc, 0, out)
        self.assertIn("RESULT: VALID", out)

    def test_V5_none_evidence_is_allowed_in_a_FIX_verdict(self):
        p = mutated("T1-minimal-VERDICT.md", "Verdict: SHIP", "Verdict: FIX")
        text = read(p).replace("[note]", "[blocker]").replace(
            'evidence: `python3 -m unittest tests.test_core.EmptyName` -> "OK"', "evidence: none")
        write(p, text)
        rc, out, _ = check(p)
        self.assertEqual(rc, 0, out)

    def test_V5_a_tagged_blocker_in_an_ESCALATE_verdict_is_allowed(self):
        p = mutated("T1-minimal-VERDICT.md", "Verdict: SHIP", "Verdict: ESCALATE")
        write(p, read(p).replace("[note]", "[blocker]"))
        rc, out, _ = check(p)
        self.assertEqual(rc, 0, out)

    def test_V4_a_verdict_with_a_criterion_missing_its_evidence_part_fails(self):
        p = mutated("T1-minimal-VERDICT.md", '| evidence: `python3 -m unittest discover -s tests` -> "Ran 6 tests in 0.004s"', "| evidence:")
        rc, out, _ = check(p)
        self.assertEqual(rules(out), {"V4"}, out)

    def test_V4_evidence_without_a_quoted_output_line_fails(self):
        p = mutated("T1-minimal-VERDICT.md", '-> "OK"', "-> OK")
        rc, out, _ = check(p)
        self.assertEqual(rules(out), {"V4"}, out)


class FieldsAndSections(unittest.TestCase):
    def test_a_field_inside_a_code_fence_does_not_count(self):
        p = mutated("T1-minimal-BUILD.md", "Weakened tests: none", "```\nWeakened tests: none\n```")
        self.assertEqual(rules(check(p)[1]), {"B6"})

    def test_bold_field_names_are_read(self):
        p = mutated("T1-minimal-RECON.md", "Files changed: none", "**Files changed:** none")
        self.assertEqual(check(p)[0], 0)

    def test_numbered_findings_are_read_and_each_needs_a_source(self):
        p = mutated("T1-minimal-RECON.md", "- The command-line entry point only calls `greet()` [src/greeter/cli.py:8]",
                    "1. The command-line entry point only calls `greet()` [src/greeter/cli.py:8]")
        self.assertEqual(check(p)[0], 0)
        p = mutated("T1-minimal-RECON.md", " [src/greeter/cli.py:8]", " [somewhere in the cli]")
        self.assertEqual(rules(check(p)[1]), {"R5"})

    def test_a_bare_placeholder_value_counts_as_empty(self):
        p = mutated("T1-minimal-RECON.md", "Question: Which function builds the greeting text in the invented greeter package?",
                    "Question: <the question>")
        self.assertEqual(rules(check(p)[1]), {"R2"})

    def test_a_url_is_a_source(self):
        p = mutated("T1-minimal-RECON.md", "[src/greeter/cli.py:8]", "[https://example.com/docs/cli]")
        self.assertEqual(check(p)[0], 0)

    def test_B5_a_short_id_is_not_a_commit_id(self):
        p = mutated("T1-minimal-BUILD.md", "- 9f8e7d6 test", "- 9f8e7 test")
        write(p, read(p).replace("- 4c5d6e7", "- 4c5d6"))
        self.assertEqual(rules(check(p)[1]), {"B5"})

    def test_the_title_may_follow_a_dash(self):
        p = mutated("T1-minimal-GATE.md", "# GATE Empty-name greeting", "# GATE - Empty-name greeting")
        self.assertEqual(check(p)[0], 0)
        p = mutated("T1-minimal-GATE.md", "# GATE Empty-name greeting", "# GATE")
        self.assertEqual(rules(check(p)[1]), {"G1"})
