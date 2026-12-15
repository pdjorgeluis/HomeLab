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


class TestedOnSentenceVariants(unittest.TestCase):
    def test_passes_on_the_short_form_without_a_version(self):
        text = "# P\n\nTested on Hermes only; other targets follow the vendors' documented conventions and are untested.\n"
        rc, out, _ = dc(tree({"README.md": text}), "--checks", "docs")
        self.assertEqual(rc, 0, out)


class DestructiveBlocks(unittest.TestCase):
    """A fenced block with `profile delete` needs DESTRUCTIVE on the nearest non-blank line above its
    opening fence and neither ` -y` nor `--yes`; a captured help block in docs/GROUNDS.md is exempt."""
    DELETE = "hermes profile delete <clone-name>"
    HELP = ("usage: hermes profile delete [-h] [-y] name\n\npositional arguments:\n  name  profile to delete\n\n"
            "options:\n  -h, --help  show this help message and exit\n  -y, --yes   skip confirmation")

    def check(self, files):
        return dc(tree(files), "--checks", "docs")

    def block(self, text, above="DESTRUCTIVE: run this yourself, never an agent.", sep="\n\n"):
        return doc(f"{above}{sep}```\n{text}\n```")

    def test_a_correct_delete_block_passes(self):
        rc, out, _ = self.check({"README.md": self.block(self.DELETE)})
        self.assertEqual(rc, 0, out)

    def test_a_correct_delete_block_passes_in_a_docs_file_too(self):
        rc, out, _ = self.check({"docs/METHOD.md": self.block(self.DELETE)})
        self.assertEqual(rc, 0, out)

    def test_delete_block_with_no_destructive_line_fails(self):
        rc, out, _ = self.check({"README.md": self.block(self.DELETE, above="Run this:")})
        self.assertEqual(rc, 1)
        self.assertIn("README.md:5: profile delete block lacks a DESTRUCTIVE line directly above it", out)

    def test_delete_block_at_the_top_of_the_file_fails(self):
        rc, out, _ = self.check({"README.md": f"```\n{self.DELETE}\n```\n\n{SENTENCE}\n"})
        self.assertEqual(rc, 1)
        self.assertIn("README.md:1: profile delete block lacks a DESTRUCTIVE line", out)

    def test_delete_block_with_dash_y_fails(self):
        rc, out, _ = self.check({"README.md": self.block("hermes profile delete -y <clone-name>")})
        self.assertEqual(rc, 1)
        self.assertIn("README.md:5: profile delete block contains -y or --yes", out)

    def test_delete_block_with_dash_dash_yes_fails(self):
        rc, out, _ = self.check({"README.md": self.block("hermes profile delete <clone-name> --yes")})
        self.assertEqual(rc, 1)
        self.assertIn("contains -y or --yes", out)

    def test_dash_y_on_a_later_line_of_the_block_fails(self):
        rc, out, _ = self.check({"README.md": self.block("echo ready\n" + self.DELETE + "\nhermes profile delete -y x")})
        self.assertEqual(rc, 1)
        self.assertIn("contains -y or --yes", out)

    def test_both_problems_are_both_reported(self):
        rc, out, _ = self.check({"README.md": self.block("hermes profile delete -y <clone-name>", above="Run this:")})
        self.assertEqual(rc, 1)
        self.assertIn("lacks a DESTRUCTIVE line", out)
        self.assertIn("contains -y or --yes", out)

    def test_blank_lines_between_the_destructive_line_and_the_fence_are_fine(self):
        rc, out, _ = self.check({"README.md": self.block(self.DELETE, sep="\n\n\n")})
        self.assertEqual(rc, 0, out)

    def test_a_destructive_line_two_non_blank_lines_up_does_not_count(self):
        rc, out, _ = self.check({"README.md": self.block(self.DELETE, above="DESTRUCTIVE: yes.\nCheck the name first.", sep="\n")})
        self.assertEqual(rc, 1)
        self.assertIn("lacks a DESTRUCTIVE line", out)

    def test_the_destructive_word_must_be_uppercase(self):
        rc, out, _ = self.check({"README.md": self.block(self.DELETE, above="Destructive: be careful.")})
        self.assertEqual(rc, 1)

    def test_a_block_without_profile_delete_is_ignored(self):
        rc, out, _ = self.check({"README.md": self.block("hermes --version", above="Run this:")})
        self.assertEqual(rc, 0, out)

    def test_profile_delete_in_prose_or_a_code_span_is_not_a_block(self):
        rc, out, _ = self.check({"README.md": doc("The `profile delete` word, and profile delete in prose.")})
        self.assertEqual(rc, 0, out)

    def test_tilde_fences_are_blocks_too(self):
        rc, out, _ = self.check({"README.md": doc(f"Run this:\n\n~~~\n{self.DELETE}\n~~~")})
        self.assertEqual(rc, 1)
        self.assertIn("lacks a DESTRUCTIVE line", out)

    def test_an_unclosed_fence_is_still_a_block(self):
        rc, out, _ = self.check({"README.md": f"# P\n\nRun this:\n\n```\n{self.DELETE}\n"})
        self.assertEqual(rc, 1)
        self.assertIn("lacks a DESTRUCTIVE line", out)

    def test_each_bad_block_in_a_file_is_reported_on_its_own_line(self):
        text = doc("Run:\n\n```\n" + self.DELETE + "\n```\n\nand\n\n```\n" + self.DELETE + "\n```")
        rc, out, _ = self.check({"README.md": text})
        self.assertEqual(rc, 1)
        self.assertIn("README.md:5:", out)
        self.assertIn("README.md:11:", out)

    def test_a_captured_help_block_in_grounds_is_exempt(self):
        text = f"# G\n\n{SENTENCE}\n\n### HELP-3 profile delete\n\n```\n{self.HELP}\n```\n"
        rc, out, _ = self.check({"docs/GROUNDS.md": text})
        self.assertEqual(rc, 0, out)

    def test_a_captured_help_block_whose_first_line_ends_in_dash_dash_help_is_exempt(self):
        text = f"# G\n\n{SENTENCE}\n\n```\nhermes profile delete --help\n{self.HELP}\n```\n"
        rc, out, _ = self.check({"docs/GROUNDS.md": text})
        self.assertEqual(rc, 0, out)

    def test_a_delete_block_in_grounds_that_is_not_a_help_block_fails(self):
        text = f"# G\n\n{SENTENCE}\n\nA quote:\n\n```\n{self.DELETE}\n```\n"
        rc, out, _ = self.check({"docs/GROUNDS.md": text})
        self.assertEqual(rc, 1)
        self.assertIn("docs/GROUNDS.md:7: profile delete block lacks a DESTRUCTIVE line", out)

    def test_a_help_looking_block_outside_grounds_is_not_exempt(self):
        rc, out, _ = self.check({"docs/METHOD.md": self.block(self.HELP, above="Captured:")})
        self.assertEqual(rc, 1)
        self.assertIn("docs/METHOD.md:5:", out)

    def test_a_help_block_in_grounds_may_have_leading_blank_lines(self):
        text = f"# G\n\n{SENTENCE}\n\n```\n\n{self.HELP}\n```\n"
        rc, out, _ = self.check({"docs/GROUNDS.md": text})
        self.assertEqual(rc, 0, out)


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
    NAMES = ["README.md", "LICENSE", "NOTICE.md", "CHANGELOG.md", "docs/ADOPTION.md", "docs/METHOD.md",
             "docs/PITFALLS.md", "docs/GROUNDS.md", "docs/PRIVACY.md",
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
