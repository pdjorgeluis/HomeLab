import importlib
import unittest

chgcheck = importlib.import_module("tools.changeprotocol.chgcheck")
_entry = importlib.import_module("tools.changeprotocol.tests.test_entry")
fixture, rules = _entry.fixture, _entry.rules


def book(steps="1. Go.\n\n   ```\n   ls\n   ```\n", confirm="Check it.\n"):
    return f"# T\n\n## Steps\n\n{steps}\n## Confirm\n\n{confirm}"


def one(cmd):
    return f"1. Go.\n\n   ```\n   {cmd}\n   ```\n"


class R1Tests(unittest.TestCase):
    def test_R1_bad_fixture_no_title(self):
        self.assertIn("R1", rules("runbook", fixture("bad/R1.md")))

    def test_R1_good_fixture(self):
        self.assertEqual(rules("runbook", fixture("good/runbook.md")), [])

    def test_R1_empty_title_text_rejected(self):
        self.assertIn("R1", rules("runbook", book().replace("# T", "# ")))

    def test_R1_empty_file_fails(self):
        self.assertIn("R1", rules("runbook", ""))


class R2Tests(unittest.TestCase):
    def test_R2_bad_fixture_steps_without_confirm_section_pinned(self):
        self.assertEqual(rules("runbook", fixture("bad/R2-no-confirm.md")), ["R2"])

    def test_R2_bad_fixture_empty_steps_section(self):
        self.assertIn("R2", rules("runbook", fixture("bad/R2-empty-steps.md")))

    def test_R2_bad_fixture_empty_confirm_section(self):
        self.assertIn("R2", rules("runbook", fixture("bad/R2-empty-confirm.md")))

    def test_R2_good_fixture(self):
        self.assertEqual(rules("runbook", book()), [])

    def test_R2_missing_steps_section(self):
        self.assertIn("R2", rules("runbook", "# T\n\n## Confirm\n\nok\n"))

    def test_R2_html_comment_does_not_count_as_content(self):
        self.assertIn("R2", rules("runbook", book(confirm="<!-- later -->\n")))

    def test_R2_heading_inside_fence_is_not_a_section(self):
        text = "# T\n\n## Steps\n\n1. Go.\n\n   ```\n   echo\n   ## Confirm\n   ```\n"
        self.assertIn("R2", rules("runbook", text))


class R3Tests(unittest.TestCase):
    def test_R3_bad_fixture_step_numbered_1_2_4(self):
        found = chgcheck.check_text("runbook", fixture("bad/R3-gap.md"))
        self.assertEqual([r for _l, r, _m in found], ["R3"])

    def test_R3_bad_fixture_no_numbered_items(self):
        self.assertIn("R3", rules("runbook", fixture("bad/R3-none.md")))

    def test_R3_good_consecutive(self):
        self.assertEqual(rules("runbook", fixture("good/runbook.md")), [])

    def test_R3_must_start_at_one(self):
        self.assertIn("R3", rules("runbook", book(one("ls").replace("1.", "2.", 1))))

    def test_R3_duplicate_number_rejected(self):
        self.assertIn("R3", rules("runbook", book(one("ls") + "\n" + one("ls"))))


class R4Tests(unittest.TestCase):
    def test_R4_bad_fixture_block_with_two_lines(self):
        self.assertEqual(rules("runbook", fixture("bad/R4-two-lines.md")), ["R4"])

    def test_R4_bad_fixture_backslash_continuation_is_two_lines(self):
        self.assertEqual(rules("runbook", fixture("bad/R4-continuation.md")), ["R4"])

    def test_R4_bad_fixture_step_without_code_block(self):
        self.assertIn("R4", rules("runbook", fixture("bad/R4-no-fence.md")))

    def test_R4_bad_fixture_two_blocks_in_one_step(self):
        self.assertIn("R4", rules("runbook", fixture("bad/R4-two-blocks.md")))

    def test_R4_bad_fixture_block_of_only_a_comment(self):
        self.assertIn("R4", rules("runbook", fixture("bad/R4-only-comment.md")))

    def test_R4_good_blank_and_comment_lines_do_not_count(self):
        self.assertEqual(rules("runbook", book(one("ls").replace("   ls\n", "\n   # why\n   ls\n\n"))), [])

    def test_R4_tilde_fence_and_unindented_fence(self):
        self.assertEqual(rules("runbook", book("1. Go.\n~~~\nls\n~~~\n")), [])

    def test_R4_unclosed_fence_fails(self):
        self.assertIn("R4", rules("runbook", "# T\n\n## Steps\n\n1. Go.\n   ```\n   ls\n\n## Confirm\n\nok\n"))

    def test_R4_error_points_at_the_step_line(self):
        found = chgcheck.check_text("runbook", fixture("bad/R4-two-lines.md"))
        self.assertEqual([(l, r) for l, r, _m in found], [(5, "R4")])


class R5Tests(unittest.TestCase):
    def test_R5_bad_fixture_and_and(self):
        self.assertEqual(rules("runbook", fixture("bad/R5-and.md")), ["R5"])

    def test_R5_bad_fixture_or_or(self):
        self.assertEqual(rules("runbook", fixture("bad/R5-or.md")), ["R5"])

    def test_R5_bad_fixture_semicolon(self):
        self.assertEqual(rules("runbook", fixture("bad/R5-semicolon.md")), ["R5"])

    def test_R5_pipeline_is_one_command(self):
        self.assertEqual(rules("runbook", book(one("ps aux | grep sync | wc -l"))), [])

    def test_R5_quoted_and_escaped_operators_allowed(self):
        for cmd in ("echo 'a && b'", 'echo "a; b || c"', "find . -exec rm {} \\;", "echo a\\;b",
                    "ls # one; two && three"):
            self.assertEqual(rules("runbook", book(one(cmd))), [], cmd)

    def test_R5_single_ampersand_and_semicolon_in_quote_ok(self):
        self.assertEqual(rules("runbook", book(one("sleep 1 &"))), [])

    def test_R5_trailing_backslash_on_a_single_line_fails(self):
        self.assertIn("R5", rules("runbook", book(one("ls \\"))))

    def test_R5_html_comment_cannot_hide_a_second_command_in_a_fence(self):
        # inside a fence, text is code, not markup: the comment-looking text is part of the line
        self.assertEqual(rules("runbook", book(one("echo '<!-- x -->'"))), [])


if __name__ == "__main__":
    unittest.main()
