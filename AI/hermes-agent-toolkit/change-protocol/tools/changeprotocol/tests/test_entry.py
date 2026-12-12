import importlib
import os
import unittest

# Imported by name so the tree's only import lines are standard-library modules.
chgcheck = importlib.import_module("tools.changeprotocol.chgcheck")

HERE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(HERE, "fixtures")


def fixture(rel):
    with open(os.path.join(FX, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def rules(kind, text):
    return [r for _line, r, _msg in chgcheck.check_text(kind, text)]


def entry(date="2026-12-12", sep="-", title="T", **over):
    f = {"What": "w", "Why": "y", "Scope": "s", "Verification": "v", "Undo": "runbooks/x.md"}
    f.update(over)
    body = "".join(f"- **{k}:** {v}\n" for k, v in f.items() if v is not None)
    return f"## {date} {sep} {title}\n{body}"


class E1Tests(unittest.TestCase):
    def test_E1_bad_fixture_date_not_on_calendar(self):
        self.assertIn("E1", rules("entry", fixture("bad/E1-date.md")))

    def test_E1_bad_fixture_empty_title(self):
        self.assertIn("E1", rules("entry", fixture("bad/E1-title.md")))

    def test_E1_bad_fixture_wrong_separator(self):
        self.assertIn("E1", rules("entry", fixture("bad/E1-sep.md")))

    def test_E1_good_fixture(self):
        self.assertEqual(rules("entry", fixture("good/entry.md")), [])

    def test_E1_feb_30_pinned_and_leap_day_accepted(self):
        self.assertIn("E1", rules("entry", entry(date="2026-02-30")))
        self.assertEqual(rules("entry", entry(date="2028-02-29")), [])
        self.assertIn("E1", rules("entry", entry(date="2026-02-29")))

    def test_E1_hyphen_en_dash_em_dash_all_accepted(self):
        for sep in ("-", "\u2013", "\u2014"):
            self.assertEqual(rules("entry", entry(sep=sep)), [], repr(sep))

    def test_E1_other_separators_rejected(self):
        for sep in ("--", "|", ":"):
            self.assertIn("E1", rules("entry", entry(sep=sep)), repr(sep))

    def test_E1_placeholder_heading_rejected(self):
        self.assertIn("E1", rules("entry", "## YYYY-MM-DD - Short title\n"))


class E2Tests(unittest.TestCase):
    def test_E2_bad_fixture_missing_field(self):
        self.assertIn("E2", rules("entry", fixture("bad/E2-missing.md")))

    def test_E2_bad_fixture_empty_value(self):
        self.assertIn("E2", rules("entry", fixture("bad/E2-empty.md")))

    def test_E2_bad_fixture_duplicate_field(self):
        self.assertIn("E2", rules("entry", fixture("bad/E2-duplicate.md")))

    def test_E2_good_multiline_values(self):
        self.assertEqual(rules("entry", fixture("good/entry-multiline.md")), [])

    def test_E2_html_comment_hides_a_field(self):
        text = entry(Scope=None) + "<!-- - **Scope:** hidden -->\n"
        self.assertIn("E2", rules("entry", text))

    def test_E2_html_comment_only_value_is_empty(self):
        self.assertIn("E2", rules("entry", entry(Why="<!-- fill me -->")))

    def test_E2_multiline_html_comment_hides_fields(self):
        text = entry(Scope=None) + "<!--\n- **Scope:** hidden\n-->\n"
        self.assertIn("E2", rules("entry", text))

    def test_E2_field_name_is_case_sensitive(self):
        self.assertIn("E2", rules("entry", entry(What=None) + "- **what:** x\n"))


class E3Tests(unittest.TestCase):
    def test_E3_bad_fixture_prose_only_undo(self):
        self.assertIn("E3", rules("entry", fixture("bad/E3.md")))

    def test_E3_runbook_path_accepted(self):
        self.assertEqual(rules("entry", entry(Undo="runbooks/a-b.md")), [])
        self.assertEqual(rules("entry", entry(Undo="See [it](docs/runbooks/a.md).")), [])
        self.assertEqual(rules("entry", entry(Undo="`../runbooks/a.md`")), [])

    def test_E3_absolute_or_wrong_path_rejected(self):
        for undo in ("/etc/runbooks/a.md", "~/runbooks/a.md", "runbooks/a.txt", "notes/a.md"):
            self.assertIn("E3", rules("entry", entry(Undo=undo)), undo)

    def test_E3_numbered_step_with_backticked_command(self):
        self.assertEqual(rules("entry", entry(Undo="1. Revert: `git revert abc`")), [])
        self.assertEqual(rules("entry", entry(Undo="\n  1) Stop it: `systemctl stop x`")), [])

    def test_E3_numbered_step_without_command_rejected(self):
        self.assertIn("E3", rules("entry", entry(Undo="1. put it back")))

    def test_E3_backticks_without_number_rejected(self):
        self.assertIn("E3", rules("entry", entry(Undo="run `git revert abc`")))


class E4C1C2Tests(unittest.TestCase):
    def test_E4_bad_fixture_no_entry(self):
        self.assertIn("E4", rules("entry", fixture("bad/E4-none.md")))
        self.assertIn("E4", rules("changelog", fixture("bad/E4-none.md")))

    def test_E4_bad_fixture_two_entries_in_entry_kind(self):
        self.assertIn("E4", rules("entry", fixture("bad/E4-two.md")))

    def test_E4_two_entries_fine_in_changelog(self):
        self.assertEqual(rules("changelog", fixture("bad/E4-two.md")), [])

    def test_E4_empty_text_fails(self):
        for kind in ("entry", "changelog"):
            self.assertIn("E4", rules(kind, ""))

    def test_C1_bad_fixture_ascending_order(self):
        self.assertIn("C1", rules("changelog", fixture("bad/C1.md")))

    def test_C1_two_entries_in_ascending_date_order_pinned(self):
        text = entry(date="2026-01-01") + "\n" + entry(date="2026-01-02")
        self.assertEqual(rules("changelog", text), ["C1"])

    def test_C1_good_newest_first_and_same_day(self):
        self.assertEqual(rules("changelog", fixture("good/changelog.md")), [])

    def test_C1_invalid_date_does_not_poison_order_check(self):
        text = entry(date="2026-03-01") + "\n" + entry(date="2026-02-30") + "\n" + entry(date="2026-02-01")
        self.assertEqual(rules("changelog", text), ["E1"])

    def test_C2_bad_fixture_stray_heading(self):
        self.assertIn("C2", rules("changelog", fixture("bad/C2.md")))

    def test_C2_preamble_allowed(self):
        self.assertEqual(rules("changelog", "# Title\n\nWords.\n\n" + entry()), [])

    def test_C2_level_three_heading_is_not_an_entry_boundary(self):
        text = entry(Why="y\n### Notes\n  more") + ""
        self.assertEqual(rules("changelog", text), [])

    def test_C2_heading_inside_fence_is_ignored(self):
        text = entry(Undo="`x`") .replace("`x`", "1. Run: `x`\n  ```\n  ## not a heading\n  ```")
        self.assertEqual(rules("changelog", text), [])


class LineTests(unittest.TestCase):
    def test_final_line_without_newline_is_read(self):
        text = entry().rstrip("\n")
        self.assertFalse(text.endswith("\n"))
        self.assertEqual(rules("entry", text), [])
        self.assertIn("E2", rules("entry", text.replace("runbooks/x.md", "")))

    def test_crlf_and_bom_accepted(self):
        text = "\ufeff" + entry().replace("\n", "\r\n")
        self.assertEqual(rules("entry", text), [])

    def test_line_numbers_point_at_the_problem(self):
        text = "intro\n\n" + entry(Why="")
        found = chgcheck.check_text("entry", text)
        self.assertEqual([(l, r) for l, r, _m in found], [(5, "E2")])


if __name__ == "__main__":
    unittest.main()
