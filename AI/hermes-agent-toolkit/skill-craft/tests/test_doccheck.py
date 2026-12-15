"""scripts/doccheck.py: required files (strict), tested-on sentence on one line, relative links,
tag check (a) dangling references and (b) untagged `hermes ...` spans, stray files.
Every tree is built from nothing: only the files each test needs, all invented."""

import os
import unittest

from .helpers import REPO, make_env, run, tree

DOCCHECK = os.path.join(REPO, "scripts", "doccheck.py")
SENTENCE = "Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested."
MAIL = "a" + "@" + "example.com"
GROUNDS = f"# Grounds\n\n{SENTENCE}\n\n| ID | Source |\n|---|---|\n| KB5 | invented quote |\n\n## CM3 - invented heading\n"


def dc(root, *args):
    return run(DOCCHECK, "--root", root, *args, env=make_env())


def doc(body):
    return f"# Page\n\n{body}\n\n{SENTENCE}\n"


class TestedOnSentence(unittest.TestCase):
    def test_passes_when_the_sentence_is_on_one_line(self):
        rc, out, _ = dc(tree({"README.md": doc("Hello.")}), "--checks", "docs")
        self.assertEqual(rc, 0, out)

    def test_fails_when_the_tested_on_sentence_is_missing(self):
        rc, out, _ = dc(tree({"README.md": "# Page\n\nHello.\n"}), "--checks", "docs")
        self.assertEqual(rc, 1)
        self.assertIn("README.md: lacks the tested-on sentence on one line", out)

    def test_fails_when_the_tested_on_sentence_is_split_over_two_lines(self):
        half = SENTENCE.split("; ")
        text = f"# Page\n\n{half[0]};\n{half[1]}\n"
        rc, out, _ = dc(tree({"docs/A.md": text}), "--checks", "docs")
        self.assertEqual(rc, 1)
        self.assertIn("docs/A.md: lacks the tested-on sentence", out)

    def test_every_docs_file_that_exists_is_checked(self):
        rc, out, _ = dc(tree({"README.md": doc("x"), "docs/A.md": doc("x"), "docs/B.md": "no sentence\n"}),
                        "--checks", "docs")
        self.assertEqual(rc, 1)
        self.assertIn("docs/B.md: lacks", out)
        self.assertNotIn("docs/A.md: lacks", out)
        self.assertNotIn("README.md: lacks", out)

    def test_curly_apostrophe_and_case_are_tolerated(self):
        text = "# P\n\n" + SENTENCE.replace("'", "\u2019").upper() + "\n"
        rc, out, _ = dc(tree({"README.md": text}), "--checks", "docs")
        self.assertEqual(rc, 0, out)

    def test_passes_when_no_document_exists_yet(self):
        rc, out, _ = dc(tree({"LICENSE": "x\n"}), "--checks", "docs")
        self.assertEqual(rc, 0, out)
        self.assertIn("0 present", out)


class Links(unittest.TestCase):
    def test_fails_on_a_broken_relative_link(self):
        rc, out, _ = dc(tree({"README.md": doc("[gone](docs/GONE.md)")}), "--checks", "docs")
        self.assertEqual(rc, 1)
        self.assertIn("README.md:3: broken link docs/GONE.md", out)

    def test_passes_on_resolving_links_with_anchor_and_title(self):
        files = {"README.md": doc('[a](docs/A.md#top) [b](docs/A.md "title") [c](docs/)'), "docs/A.md": doc("[up](../README.md)")}
        rc, out, _ = dc(tree(files), "--checks", "docs")
        self.assertEqual(rc, 0, out)

    def test_ignores_urls_mail_links_and_pure_anchors(self):
        text = doc(f"[u](https://example.com/x) [m](mailto:{MAIL}) [h](#here)")
        rc, out, _ = dc(tree({"README.md": text}), "--checks", "docs")
        self.assertEqual(rc, 0, out)

    def test_ignores_links_inside_fenced_blocks_and_inline_code(self):
        text = doc("```\n[x](missing.md)\n```\n\nand `[y](missing.md)` too")
        rc, out, _ = dc(tree({"README.md": text}), "--checks", "docs")
        self.assertEqual(rc, 0, out)


class Tags(unittest.TestCase):
    def test_fails_on_an_untagged_hermes_span(self):
        rc, out, _ = dc(tree({"README.md": doc("Run `hermes status` now.")}), "--checks", "tags")
        self.assertEqual(rc, 1)
        self.assertIn("README.md:3: untagged `hermes ...` span", out)

    def test_passes_when_the_line_carries_any_allowed_tag(self):
        for tag in ("[help: KB5]", "[docs: CM3]", "[convention]", "[observed]"):
            with self.subTest(tag):
                files = {"README.md": doc(f"Run `hermes status` {tag}."), "docs/GROUNDS.md": GROUNDS}
                rc, out, _ = dc(tree(files), "--checks", "tags")
                self.assertEqual(rc, 0, out)

    def test_a_tag_on_another_line_does_not_count(self):
        rc, out, _ = dc(tree({"README.md": doc("Run `hermes status`.\n[convention]")}), "--checks", "tags")
        self.assertEqual(rc, 1)

    def test_a_tag_inside_a_code_span_does_not_count(self):
        rc, out, _ = dc(tree({"README.md": doc("Run `hermes status` and `[convention]`.")}), "--checks", "tags")
        self.assertEqual(rc, 1)

    def test_fenced_blocks_are_exempt_from_the_span_rule(self):
        rc, out, _ = dc(tree({"README.md": doc("```\n`hermes status`\n```")}), "--checks", "tags")
        self.assertEqual(rc, 0, out)

    def test_grounds_is_exempt_from_the_span_rule(self):
        files = {"docs/GROUNDS.md": GROUNDS + "\nSee `hermes status --help`.\n"}
        rc, out, _ = dc(tree(files), "--checks", "tags")
        self.assertEqual(rc, 0, out)

    def test_a_bare_hermes_span_or_other_word_is_not_a_command(self):
        text = doc("The `hermes` name, `hermes-agent` and `not hermes status` are prose.")
        rc, out, _ = dc(tree({"README.md": text}), "--checks", "tags")
        self.assertEqual(rc, 0, out)

    def test_double_backtick_span_is_detected(self):
        rc, out, _ = dc(tree({"README.md": doc("Run ``hermes --version`` now.")}), "--checks", "tags")
        self.assertEqual(rc, 1)

    def test_fails_on_a_dangling_tag_reference(self):
        files = {"README.md": doc("A claim [docs: ZZ9]."), "docs/GROUNDS.md": GROUNDS}
        rc, out, _ = dc(tree(files), "--checks", "tags")
        self.assertEqual(rc, 1)
        self.assertIn("README.md:3: dangling [docs: ZZ9]", out)

    def test_dangling_help_reference_when_grounds_is_absent(self):
        rc, out, _ = dc(tree({"docs/A.md": doc("A claim [help: KB5].")}), "--checks", "tags")
        self.assertEqual(rc, 1)
        self.assertIn("dangling [help: KB5]", out)

    def test_ids_defined_by_table_row_or_heading_resolve(self):
        files = {"README.md": doc("One [docs: KB5], two [help: CM3], both [docs: KB5, CM3]."), "docs/GROUNDS.md": GROUNDS}
        rc, out, _ = dc(tree(files), "--checks", "tags")
        self.assertEqual(rc, 0, out)

    def test_an_id_mentioned_only_in_grounds_prose_is_not_defined(self):
        grounds = GROUNDS + "\nSee also QQ7 in passing.\n"
        files = {"README.md": doc("A claim [docs: QQ7]."), "docs/GROUNDS.md": grounds}
        rc, out, _ = dc(tree(files), "--checks", "tags")
        self.assertEqual(rc, 1)

    def test_references_inside_grounds_itself_are_not_checked(self):
        files = {"docs/GROUNDS.md": GROUNDS + "\nLinked [docs: NOPE1] here.\n"}
        rc, out, _ = dc(tree(files), "--checks", "tags")
        self.assertEqual(rc, 0, out)

    def test_passes_when_no_document_exists_yet(self):
        rc, out, _ = dc(tree({"LICENSE": "x\n"}), "--checks", "tags")
        self.assertEqual(rc, 0, out)


class Hygiene(unittest.TestCase):
    def test_fails_on_a_stray_report_file(self):
        rc, out, _ = dc(tree({"report.md": "x\n"}), "--checks", "hygiene")
        self.assertEqual(rc, 1)
        self.assertIn("stray file: report.md", out)

    def test_fails_on_bytecode_cache_backup_and_env_files(self):
        stray = ["a/__pycache__/m.cpython-314.pyc", "m.pyc", "notes.md.bak", "notes.bak2", "x.md~", ".env", ".env.local", "x.orig"]
        for name in stray:
            with self.subTest(name):
                rc, out, _ = dc(tree({name: "x\n"}), "--checks", "hygiene")
                self.assertEqual(rc, 1, out)
                self.assertIn("stray file", out)

    def test_passes_on_a_clean_tree_and_ignores_the_git_folder(self):
        rc, out, _ = dc(tree({"README.md": "x\n", ".git/report.md": "x\n", "scripts/a.py": "x\n"}), "--checks", "hygiene")
        self.assertEqual(rc, 0, out)


class StrictFiles(unittest.TestCase):
    NAMES = ["README.md", "LICENSE", "NOTICE.md", "CHANGELOG.md", "docs/ADOPTION.md", "docs/PRACTICES.md",
             "docs/CHECKER.md", "docs/GROUNDS.md", "docs/PRIVACY.md", "tools/skill-craft/skillcheck.py",
             "scripts/check.sh", "scripts/doccheck.py", "scripts/privacy-scan.py"]
    FOLDER = "tests/"

    def complete(self):
        files = {n: "x\n" for n in self.NAMES}
        files["tests/__init__.py"] = ""
        return tree(files)

    def test_strict_names_every_missing_file(self):
        rc, out, _ = dc(tree({"LICENSE": "x\n"}), "--strict", "--checks", "files")
        self.assertEqual(rc, 1)
        for name in self.NAMES + [self.FOLDER]:
            if name != "LICENSE":
                self.assertIn(f"strict: {name} is missing", out)
        self.assertNotIn("LICENSE is missing", out)

    def test_strict_passes_on_the_complete_set_without_agents(self):
        rc, out, _ = dc(self.complete(), "--strict", "--checks", "files")
        self.assertEqual(rc, 0, out)

    def test_a_file_named_tests_does_not_satisfy_the_tests_folder(self):
        files = {n: "x\n" for n in self.NAMES}
        files["tests"] = "x\n"
        rc, out, _ = dc(tree(files), "--strict", "--checks", "files")
        self.assertEqual(rc, 1)
        self.assertIn("strict: tests/ is missing", out)

    def test_agents_file_is_demanded_only_with_strict_agents(self):
        t = self.complete()
        self.assertEqual(dc(t, "--strict", "--checks", "files")[0], 0)
        rc, out, _ = dc(t, "--strict", "--strict-agents", "--checks", "files")
        self.assertEqual(rc, 1)
        self.assertIn("strict: AGENTS.md is missing", out)

    def test_without_strict_nothing_is_demanded(self):
        rc, out, _ = dc(tree({"x.txt": "x\n"}), "--checks", "files")
        self.assertEqual(rc, 0, out)


class Usage(unittest.TestCase):
    def test_missing_root_exits_2(self):
        rc, _, err = dc("/nonexistent-dir-xyz")
        self.assertEqual(rc, 2)

    def test_unknown_check_name_exits_2(self):
        rc, _, err = dc(tree({"a": "x\n"}), "--checks", "bogus")
        self.assertEqual(rc, 2)

    def test_default_runs_every_check(self):
        rc, out, _ = dc(tree({"report.md": "x\n", "README.md": "no sentence [x](gone.md) `hermes ls`\n"}))
        self.assertEqual(rc, 1)
        for part in ("stray file", "tested-on", "broken link", "untagged"):
            self.assertIn(part, out)


if __name__ == "__main__":
    unittest.main()
