"""tools/skill-craft/skillcheck.py: one test per rule id, the invented fixtures, parser cases, usage errors
and the read-only guarantee. Trees are built from nothing in scratch folders; every name is invented."""

import os
import shutil
import unittest

from .helpers import REPO, make_env, mkd, run, tree

CHECK = os.path.join(REPO, "tools", "skill-craft", "skillcheck.py")
FIX = os.path.join(REPO, "tests", "fixtures")


def sc(*args):
    return run(CHECK, *args, env=make_env())


def lines(out):
    return [l for l in out.split("\n") if l]


def md(name="demo-skill", desc="Tidy the demo notes", body="# Demo\n\nSteps.\n", extra=""):
    head = "---\n" + (f"name: {name}\n" if name is not None else "") + \
           (f"description: {desc}\n" if desc is not None else "") + extra + "---\n"
    return head + body


def one(files, *flags):
    root = tree(files)
    rc, out, err = sc(*flags, root)
    return rc, lines(out), err, root


def fixture_flags(fid):
    p = os.path.join(FIX, fid, "FLAGS")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return f.read().split()
    return []


class Fixtures(unittest.TestCase):
    def check_fixture(self, fid, rid, rc_expected):
        rc, out, err = sc(*fixture_flags(fid), os.path.join(FIX, fid))
        found = lines(out)
        self.assertEqual(rc, rc_expected, (out, err))
        self.assertEqual(len(found), 1, found)
        self.assertRegex(found[0], r"^\S.*SKILL\.md:\d+: " + rid + r": ")
        return found[0]

    def test_SK1_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK1", "SK1", 1)

    def test_SK2_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK2", "SK2", 1)

    def test_SK3_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK3", "SK3", 1)

    def test_SK4_fixture_prints_one_line_listing_both_paths(self):
        line = self.check_fixture("SK4", "SK4", 1)
        self.assertIn("SK4/demo-skill/SKILL.md", line)
        self.assertIn("SK4/extras/demo-skill/SKILL.md", line)

    def test_SK5_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK5", "SK5", 1)

    def test_SK5_prefix_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK5-prefix", "SK5", 1)

    def test_SK6_fixture_prints_one_line_and_exits_1(self):
        self.assertIn("references/missing.md", self.check_fixture("SK6", "SK6", 1))

    def test_SK7_fixture_is_a_warning_with_exit_0(self):
        self.check_fixture("SK7", "SK7", 0)

    def test_SK8_fixture_is_a_warning_with_exit_0(self):
        self.check_fixture("SK8", "SK8", 0)

    def test_SK9_fixture_prints_one_line_and_exits_1(self):
        self.check_fixture("SK9", "SK9", 1)

    def test_clean_fixture_prints_nothing_and_exits_0(self):
        rc, out, err = sc(os.path.join(FIX, "clean"))
        self.assertEqual((rc, out), (0, ""))
        self.assertIn("2 skills, 0 errors, 0 warnings", err)


class RuleSK1(unittest.TestCase):
    def test_SK1_missing_frontmatter(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": "# Demo\n\nSteps.\n"})
        self.assertEqual(rc, 1)
        self.assertRegex(found[0], r"SKILL\.md:1: SK1: frontmatter is missing")

    def test_SK1_frontmatter_not_closed(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": "---\nname: demo-skill\ndescription: x\n\nBody\n"})
        self.assertEqual(rc, 1)
        self.assertIn("SK1: frontmatter is not closed", found[0])

    def test_SK1_a_leading_blank_line_means_no_frontmatter_at_byte_zero(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": "\n" + md()})
        self.assertEqual(rc, 1)
        self.assertIn("SK1", found[0])

    def test_SK1_missing_name(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(name=None)})
        self.assertEqual(rc, 1)
        self.assertIn("SK1: frontmatter has no non-empty `name`", found[0])

    def test_SK1_empty_description_value(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(desc="")})
        self.assertEqual(rc, 1)
        self.assertIn("`description`", found[0])

    def test_SK1_empty_body(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(body="\n  \n")})
        self.assertEqual(rc, 1)
        self.assertRegex(found[0], r":0: SK1: the body is empty")

    def test_SK1_tab_indented_frontmatter_is_unparseable(self):
        text = "---\nname: demo-skill\ndescription: x\nmeta:\n\tkey: value\n---\nBody\n"
        rc, found, _, _ = one({"demo-skill/SKILL.md": text})
        self.assertEqual(rc, 1)
        self.assertRegex(found[0], r"SKILL\.md:5: SK1: frontmatter cannot be parsed: tab")

    def test_SK1_line_that_is_not_a_key_value_pair(self):
        text = "---\nname: demo-skill\njust some words\ndescription: x\n---\nBody\n"
        rc, found, _, _ = one({"demo-skill/SKILL.md": text})
        self.assertEqual(rc, 1)
        self.assertRegex(found[0], r":3: SK1: frontmatter cannot be parsed")

    def test_SK1_unclosed_quote_is_unparseable(self):
        text = "---\nname: demo-skill\ndescription: \"never closed\n---\nBody\n"
        rc, found, _, _ = one({"demo-skill/SKILL.md": text})
        self.assertEqual(rc, 1)
        self.assertIn("quoted value is not closed", found[0])

    def test_SK1_broken_skill_does_not_cascade_into_other_rules(self):
        rc, found, _, _ = one({"Wrong_Folder/SKILL.md": "no frontmatter\n"})
        self.assertEqual([f.split(": ")[1] for f in found], ["SK1"])

    def test_SK1_crlf_line_endings_parse(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md().replace("\n", "\r\n")})
        self.assertEqual((rc, found), (0, []))


class RuleSK2SK3(unittest.TestCase):
    def test_SK2_each_bad_name_is_reported(self):
        for bad in ("Demo", "demo_skill", "-demo", "demo-", "de--mo", "a" * 65, "demo skill"):
            with self.subTest(bad):
                rc, found, _, _ = one({"demo/SKILL.md": md(name=bad)})
                self.assertEqual(rc, 1)
                self.assertTrue(any(": SK2: " in f for f in found), found)

    def test_SK2_good_names_pass_including_the_longest(self):
        for good in ("demo-skill", "a", "a1-b2", "a" * 64):
            with self.subTest(good):
                self.assertEqual(one({f"{good}/SKILL.md": md(name=good)})[:2], (0, []))

    def test_SK3_name_must_equal_the_folder(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(name="alpha-notes")})
        self.assertEqual(rc, 1)
        self.assertRegex(found[0], r":2: SK3: ")

    def test_SK3_a_quoted_name_is_read_without_its_quotes(self):
        for q in ('"demo-skill"', "'demo-skill'"):
            with self.subTest(q):
                self.assertEqual(one({"demo-skill/SKILL.md": md(name=q)})[:2], (0, []))


class RuleSK4(unittest.TestCase):
    def test_SK4_nested_category_duplicate_lists_both_paths(self):
        rc, found, _, root = one({"demo-skill/SKILL.md": md(), "cat/sub/demo-skill/SKILL.md": md()})
        self.assertEqual(rc, 1)
        self.assertEqual(len(found), 1)
        self.assertIn(os.path.join(root, "demo-skill", "SKILL.md"), found[0])
        self.assertIn(os.path.join(root, "cat", "sub", "demo-skill", "SKILL.md"), found[0])
        self.assertIn("used by 2 skills", found[0])

    def test_SK4_three_copies_are_one_finding_naming_all_three(self):
        rc, found, _, _ = one({"a/demo-skill/SKILL.md": md(), "b/demo-skill/SKILL.md": md(),
                               "c/demo-skill/SKILL.md": md()})
        self.assertEqual(len(found), 1)
        self.assertIn("used by 3 skills", found[0])

    def test_SK4_distinct_names_are_fine(self):
        files = {"demo-skill/SKILL.md": md(), "alpha-notes/SKILL.md": md(name="alpha-notes")}
        self.assertEqual(one(files)[:2], (0, []))


class RuleSK5(unittest.TestCase):
    def test_SK5_default_ceiling_is_1024_inclusive(self):
        self.assertEqual(one({"demo-skill/SKILL.md": md(desc="x" * 1024)})[:2], (0, []))
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(desc="x" * 1025)})
        self.assertEqual(rc, 1)
        self.assertIn("1025 characters", found[0])

    def test_SK5_max_description_flag_sets_the_ceiling(self):
        files = {"demo-skill/SKILL.md": md(desc="x" * 61)}
        self.assertEqual(one(files, "--max-description", "60")[0], 1)
        self.assertEqual(one(files, "--max-description", "61")[0], 0)

    def test_SK5_description_prefix_is_case_sensitive(self):
        ok = {"demo-skill/SKILL.md": md(desc="Use when tidying")}
        bad = {"demo-skill/SKILL.md": md(desc="use when tidying")}
        self.assertEqual(one(ok, "--description-prefix", "Use when")[0], 0)
        rc, found, _, _ = one(bad, "--description-prefix", "Use when")
        self.assertEqual(rc, 1)
        self.assertIn("SK5: description does not start with", found[0])

    def test_SK5_without_the_flags_no_convention_applies(self):
        self.assertEqual(one({"demo-skill/SKILL.md": md(desc="anything at all")})[:2], (0, []))

    def test_SK5_folded_block_description_is_joined_and_measured(self):
        text = "---\nname: demo-skill\ndescription: >\n  first part\n  second part\n---\nBody\n"
        rc, found, _, _ = one({"demo-skill/SKILL.md": text}, "--max-description", "21")
        self.assertEqual(rc, 1)
        self.assertIn("22 characters", found[0])  # "first part second part"
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "22")[0], 0)

    def test_SK5_literal_block_description_keeps_line_breaks(self):
        text = "---\nname: demo-skill\ndescription: |-\n  one\n  two\n---\nBody\n"
        rc, found, _, _ = one({"demo-skill/SKILL.md": text}, "--max-description", "6")
        self.assertEqual(rc, 1)
        self.assertIn("7 characters", found[0])  # "one\ntwo"

    def test_SK5_chop_indicators_do_not_change_the_measured_length(self):
        for mark in (">", ">-", ">+", "|", "|-", "|+"):
            with self.subTest(mark):
                text = f"---\nname: demo-skill\ndescription: {mark}\n  abcdef\n\n---\nBody\n"
                self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "6")[0], 0)

    def test_SK5_quoted_description_with_escapes_and_a_trailing_comment(self):
        text = '---\nname: demo-skill\ndescription: "a \\"quoted\\" word"  # note\n---\nBody\n'
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "15")[0], 0)
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "14")[0], 1)

    def test_SK5_single_quoted_apostrophe_is_unescaped(self):
        text = "---\nname: demo-skill\ndescription: 'it''s ok'\n---\nBody\n"
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "7")[0], 0)

    def test_SK5_nested_keys_are_skipped_and_other_keys_are_ignored(self):
        text = ("---\nname: demo-skill\nmetadata:\n  author: someone\n  tags:\n    - a\n"
                "description: fine\nversion: 1.0\n---\nBody\n")
        self.assertEqual(one({"demo-skill/SKILL.md": text})[:2], (0, []))

    def test_SK5_plain_value_continued_on_an_indented_line(self):
        text = "---\nname: demo-skill\ndescription: first\n  second\n---\nBody\n"
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "12")[0], 0)
        self.assertEqual(one({"demo-skill/SKILL.md": text}, "--max-description", "11")[0], 1)


class RuleSK6(unittest.TestCase):
    def body(self, text):
        return md(body="# Demo\n\n" + text + "\n")

    def test_SK6_missing_link_target_inline_code_and_bare_token_are_each_found(self):
        text = "See [guide](references/a.md), `templates/b.txt` and scripts/c.sh now."
        rc, found, _, _ = one({"demo-skill/SKILL.md": self.body(text)})
        self.assertEqual(rc, 1)
        self.assertEqual(len(found), 3)
        for want in ("references/a.md", "templates/b.txt", "scripts/c.sh"):
            self.assertTrue(any(want in f for f in found), (want, found))

    def test_SK6_existing_files_and_folders_pass(self):
        files = {"demo-skill/SKILL.md": self.body("Read references/a.md and assets/pics/x.png (see references)."),
                 "demo-skill/references/a.md": "x\n", "demo-skill/assets/pics/x.png": "x\n"}
        self.assertEqual(one(files)[:2], (0, []))

    def test_SK6_fenced_code_block_naming_a_missing_file_does_not_trigger(self):
        for fence in ("```", "~~~", "````"):
            with self.subTest(fence):
                text = f"{fence}\nrun references/missing.md\n{fence}\n"
                self.assertEqual(one({"demo-skill/SKILL.md": self.body(text)})[:2], (0, []))

    def test_SK6_text_after_a_closed_fence_is_checked_again(self):
        text = "```\nreferences/inside.md\n```\n\nreferences/outside.md"
        rc, found, _, _ = one({"demo-skill/SKILL.md": self.body(text)})
        self.assertEqual(len(found), 1)
        self.assertIn("references/outside.md", found[0])

    def test_SK6_a_shorter_closing_run_does_not_close_the_fence(self):
        text = "````\n```\nreferences/inside.md\n````\n"
        self.assertEqual(one({"demo-skill/SKILL.md": self.body(text)})[:2], (0, []))

    def test_SK6_placeholder_paths_are_skipped(self):
        text = "Write references/<topic>.md and scripts/*.sh and templates/x-<n>.txt."
        self.assertEqual(one({"demo-skill/SKILL.md": self.body(text)})[:2], (0, []))

    def test_SK6_trailing_punctuation_is_trimmed(self):
        text = "(see references/a.md), then references/a.md. Or references/a.md, ok."
        files = {"demo-skill/SKILL.md": self.body(text), "demo-skill/references/a.md": "x\n"}
        self.assertEqual(one(files)[:2], (0, []))

    def test_SK6_the_same_missing_path_is_reported_once_at_its_first_line(self):
        text = "references/x.md\n\nagain references/x.md"
        rc, found, _, _ = one({"demo-skill/SKILL.md": self.body(text)})
        self.assertEqual(len(found), 1)
        self.assertRegex(found[0], r"SKILL\.md:7: SK6")

    def test_SK6_urls_and_longer_words_are_not_support_paths(self):
        text = "Visit https://example.com/references/a.md or the my-references/b.md note."
        self.assertEqual(one({"demo-skill/SKILL.md": self.body(text)})[:2], (0, []))

    def test_SK6_a_leading_dot_slash_is_allowed(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": self.body("Read ./references/a.md")})
        self.assertEqual(rc, 1)
        self.assertIn("references/a.md", found[0])


class RuleSK7SK8SK9(unittest.TestCase):
    def test_SK7_unmentioned_support_folder_with_a_file_warns(self):
        files = {"demo-skill/SKILL.md": md(), "demo-skill/assets/deep/x.bin": "x\n"}
        rc, found, err, _ = one(files)
        self.assertEqual(rc, 0)
        self.assertRegex(found[0], r"SKILL\.md:0: SK7: folder assets/")
        self.assertIn("1 warnings", err)

    def test_SK7_mention_even_inside_a_fence_counts_and_empty_folders_do_not_warn(self):
        root = tree({"demo-skill/SKILL.md": md(body="# Demo\n\n```\nls references\n```\n"),
                     "demo-skill/references/a.md": "x\n"})
        os.makedirs(os.path.join(root, "demo-skill", "templates"))
        rc, out, _ = sc(root)
        self.assertEqual((rc, out), (0, ""))

    def test_SK8_default_limit_is_500_lines(self):
        ok = {"demo-skill/SKILL.md": md(body="x\n" * 500)}
        over = {"demo-skill/SKILL.md": md(body="x\n" * 501)}
        self.assertEqual(one(ok)[:2], (0, []))
        rc, found, _, _ = one(over)
        self.assertEqual(rc, 0)
        self.assertIn("SK8: body has 501 lines, more than 500", found[0])

    def test_SK8_max_lines_flag(self):
        rc, found, _, _ = one({"demo-skill/SKILL.md": md(body="a\nb\nc\n")}, "--max-lines", "2")
        self.assertIn("SK8", found[0])

    def test_SK8_word_bounds_apply_only_when_set(self):
        files = {"demo-skill/SKILL.md": md(body="one two three\n")}
        self.assertEqual(one(files)[:2], (0, []))
        rc, found, _, _ = one(files, "--min-words", "4")
        self.assertIn("3 words, fewer than 4", found[0])
        rc, found, _, _ = one(files, "--max-words", "2")
        self.assertIn("3 words, more than 2", found[0])
        self.assertEqual(one(files, "--min-words", "3", "--max-words", "3")[:2], (0, []))

    def test_SK8_never_uses_the_stock_linters_character_figure(self):
        big = "word " * 6000  # 30,000 characters on one line
        self.assertEqual(one({"demo-skill/SKILL.md": md(body=big + "\n")})[:2], (0, []))

    def test_SK9_heading_of_any_level_and_case_satisfies_it(self):
        for h in ("# When to Use", "### WHEN TO USE ###", "## when to use"):
            with self.subTest(h):
                files = {"demo-skill/SKILL.md": md(body=f"{h}\n\ntext\n")}
                rc, found, _, _ = one(files, "--require-when-to-use")
                self.assertEqual((rc, found), (0, []))

    def test_SK9_a_mention_in_prose_or_a_fence_is_not_a_heading(self):
        for body in ("When to use this: always\n", "```\n# When to Use\n```\n"):
            with self.subTest(body):
                rc, found, _, _ = one({"demo-skill/SKILL.md": md(body=body)}, "--require-when-to-use")
                self.assertEqual(rc, 1)
                self.assertIn("SK9", found[0])

    def test_SK9_is_off_without_its_flag(self):
        self.assertEqual(one({"demo-skill/SKILL.md": md()})[:2], (0, []))


class Output(unittest.TestCase):
    def test_quiet_hides_warnings_on_stdout_but_counts_them_on_stderr(self):
        root = os.path.join(FIX, "SK7")
        rc, out, err = sc("--quiet", root)
        self.assertEqual((rc, out), (0, ""))
        self.assertIn("1 warnings", err)

    def test_quiet_still_prints_errors(self):
        rc, out, _ = sc("--quiet", os.path.join(FIX, "SK6"))
        self.assertEqual(rc, 1)
        self.assertIn("SK6", out)

    def test_skipped_directories_are_not_scanned(self):
        files = {d + "/old-skill/SKILL.md": "garbage\n" for d in (".git", ".hub", ".archive", "cat/.archive")}
        files["demo-skill/SKILL.md"] = md()
        rc, out, err = sc(tree(files))
        self.assertEqual((rc, out), (0, ""))
        self.assertIn("1 skills", err)

    def test_a_skill_directly_in_root_takes_the_root_folder_name(self):
        root = os.path.join(mkd("sc-"), "demo-skill")
        tree({"SKILL.md": md()}, root=root)
        self.assertEqual(sc(root)[:2], (0, ""))

    def test_findings_are_sorted_by_path_then_line(self):
        files = {"b-skill/SKILL.md": md(name="b-skill", desc=None), "a-skill/SKILL.md": md(name="a-skill", desc=None)}
        rc, out, _ = sc(tree(files))
        paths = [l.split(":")[0] for l in lines(out)]
        self.assertEqual(paths, sorted(paths))

    def test_a_folder_with_no_skills_is_clean(self):
        rc, out, err = sc(tree({"notes.txt": "x\n"}))
        self.assertEqual((rc, out), (0, ""))
        self.assertIn("0 skills, 0 errors, 0 warnings", err)

    def test_help_names_every_flag_of_the_contract(self):
        rc, out, _ = sc("--help")
        self.assertEqual(rc, 0)
        for flag in ("--max-description", "--description-prefix", "--max-lines", "--min-words", "--max-words",
                     "--require-when-to-use", "--split", "--quiet"):
            self.assertIn(flag, out)


class Usage(unittest.TestCase):
    def test_missing_folder_exits_2(self):
        rc, out, err = sc("/nonexistent-dir-xyz")
        self.assertEqual((rc, out), (2, ""))
        self.assertIn("not a directory", err)

    def test_no_root_exits_2(self):
        self.assertEqual(sc()[0], 2)

    def test_a_file_instead_of_a_folder_exits_2(self):
        root = tree({"a.txt": "x\n"})
        self.assertEqual(sc(os.path.join(root, "a.txt"))[0], 2)

    def test_two_roots_exit_2(self):
        a, b = tree({"a": "x\n"}), tree({"b": "x\n"})
        self.assertEqual(sc(a, b)[0], 2)

    def test_bad_flag_values_exit_2(self):
        root = tree({"a": "x\n"})
        for args in (("--max-description", "abc"), ("--max-description", "0"), ("--max-lines", "-3"),
                     ("--min-words", "x"), ("--min-words", "9", "--max-words", "2"), ("--no-such-flag",)):
            with self.subTest(args):
                self.assertEqual(sc(*args, root)[0], 2)


class ReadOnly(unittest.TestCase):
    def snapshot(self, root):
        snap = {}
        for d, dirs, files in os.walk(root):
            for n in dirs + files:
                p = os.path.join(d, n)
                st = os.stat(p)
                data = None
                if os.path.isfile(p):
                    with open(p, "rb") as f:
                        data = f.read()
                snap[os.path.relpath(p, root)] = (st.st_mtime_ns, st.st_size, data)
        return snap

    def test_running_the_checker_changes_no_byte_no_time_and_adds_no_file(self):
        copy = os.path.join(mkd("sc-ro-"), "fixtures")
        shutil.copytree(FIX, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for p in (os.path.join(copy, "SK1", "demo-skill", "SKILL.md"), os.path.join(copy, "clean", "demo-skill", "SKILL.md")):
            os.utime(p, ns=(1_000_000_000_000_000_000, 1_000_000_000_000_000_000))
        before = self.snapshot(copy)
        for fid in os.listdir(copy):
            if os.path.isdir(os.path.join(copy, fid)) and fid != "split":
                sc(*fixture_flags(fid), os.path.join(copy, fid))
        sc("--split", os.path.join(copy, "split", "original.md"), os.path.join(copy, "split", "part-a.md"),
           os.path.join(copy, "split", "part-b.md"))
        sc(copy)
        self.assertEqual(self.snapshot(copy), before)

    def test_the_checker_source_opens_no_file_for_writing_and_imports_only_the_standard_library(self):
        with open(CHECK, encoding="utf-8") as f:
            src = f.read()
        for risky in ("open(path, \"w", "\"wb\"", "'wb'", "os.remove", "os.rename", "shutil", "subprocess",
                      "socket", "urllib", "eval(", "exec("):
            self.assertNotIn(risky, src)


if __name__ == "__main__":
    unittest.main()
