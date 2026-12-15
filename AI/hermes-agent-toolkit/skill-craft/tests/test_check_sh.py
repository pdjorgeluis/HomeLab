"""scripts/check.sh validates whatever exists now, passes on the code-only tree, fails on a bad
document, a stray file or a leak, and demands the complete set under SC_STRICT=1.
Each case runs a scratch tree holding the scripts, the checker and the fixtures (copied) plus the
files the test writes."""

import os
import shutil
import subprocess
import unittest

from .helpers import REPO, make_env, mkd, tree

SENTENCE = "Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested."
INVENTED_TERM = "zorblax"


def code_tree(extra=None):
    """A scratch project holding the scripts, the checker and the fixtures; `extra` adds invented files."""
    dst = os.path.join(mkd("sc-copy-"), "p")
    keep = shutil.ignore_patterns("__pycache__")
    for part in ("scripts", "tools", os.path.join("tests", "fixtures")):
        shutil.copytree(os.path.join(REPO, part), os.path.join(dst, part), ignore=keep)
    tree(extra or {}, root=dst)
    return dst


def check_sh(root, **extra):
    env = make_env(SC_NESTED="1", **extra)
    p = subprocess.run(["bash", os.path.join(root, "scripts", "check.sh")], capture_output=True, timeout=240,
                       env=env, cwd=root)
    return p.returncode, p.stdout.decode()


def last_line(out):
    return out.rstrip().splitlines()[-1]


class CheckScript(unittest.TestCase):
    def test_passes_on_the_code_only_tree_with_no_documents(self):
        rc, out = check_sh(code_tree())
        self.assertEqual(rc, 0, out)
        self.assertEqual(last_line(out), "ALL CHECKS PASSED")

    def test_passes_with_a_good_readme_and_a_good_grounds(self):
        files = {"README.md": f"# P\n\nRun `hermes status` [help: KB5].\n\n{SENTENCE}\n",
                 "docs/GROUNDS.md": f"# G\n\n{SENTENCE}\n\n| KB5 | invented |\n"}
        rc, out = check_sh(code_tree(files))
        self.assertEqual(rc, 0, out)
        self.assertEqual(last_line(out), "ALL CHECKS PASSED")

    def test_fails_without_the_tested_on_sentence(self):
        rc, out = check_sh(code_tree({"README.md": "# P\n\nNothing.\n"}))
        self.assertEqual(rc, 1, out)
        self.assertEqual(last_line(out), "CHECKS FAILED")
        self.assertIn("README.md: lacks the tested-on sentence", out)

    def test_fails_on_a_broken_relative_link(self):
        rc, out = check_sh(code_tree({"README.md": f"# P\n\n[x](docs/GONE.md)\n\n{SENTENCE}\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("broken link docs/GONE.md", out)

    def test_fails_on_an_untagged_hermes_span(self):
        rc, out = check_sh(code_tree({"README.md": f"# P\n\nRun `hermes ls`.\n\n{SENTENCE}\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("untagged `hermes ...` span", out)

    def test_fails_on_a_dangling_tag_reference(self):
        rc, out = check_sh(code_tree({"README.md": f"# P\n\nA claim [docs: ZZ9].\n\n{SENTENCE}\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("dangling [docs: ZZ9]", out)

    def test_fails_on_a_stray_file(self):
        rc, out = check_sh(code_tree({"report.md": "x\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("stray file: report.md", out)

    def test_fails_on_a_secret_shaped_string(self):
        rc, out = check_sh(code_tree({"notes.txt": "token = " + "ghp_" + "a1b2c3d4e5f6g7h8\n"}))
        self.assertEqual(rc, 1, out)
        self.assertEqual(last_line(out), "CHECKS FAILED")
        self.assertIn("notes.txt:1: github token prefix", out)

    def test_term_from_wd_terms_file_fails_the_scan(self):
        terms = os.path.join(mkd("sc-terms-"), "t.txt")
        with open(terms, "w") as f:
            f.write(INVENTED_TERM + "\n")
        t = code_tree({"notes.txt": f"about {INVENTED_TERM}\n"})
        rc, out = check_sh(t, SC_TERMS_FILE=terms)
        self.assertEqual(rc, 1, out)
        self.assertIn("forbidden term", out)
        self.assertEqual(check_sh(t)[0], 0)

    def test_unreadable_wd_terms_file_fails(self):
        rc, out = check_sh(code_tree(), SC_TERMS_FILE="/nonexistent-terms.txt")
        self.assertEqual(rc, 1, out)
        self.assertEqual(last_line(out), "CHECKS FAILED")


class Strict(unittest.TestCase):
    NAMES = ["README.md", "LICENSE", "NOTICE.md", "CHANGELOG.md", "docs/ADOPTION.md", "docs/PRACTICES.md",
             "docs/CHECKER.md", "docs/GROUNDS.md", "docs/PRIVACY.md"]

    def complete(self):
        files = {n: f"# {n}\n\n{SENTENCE}\n" for n in self.NAMES}
        return code_tree(files)  # scripts/, tools/ and tests/ come from the copy

    def test_strict_fails_on_the_code_only_tree_and_names_the_missing_files(self):
        rc, out = check_sh(code_tree(), SC_STRICT="1")
        self.assertEqual(rc, 1, out)
        self.assertEqual(last_line(out), "CHECKS FAILED")
        for name in self.NAMES:
            self.assertIn(f"strict: {name} is missing", out)

    def test_strict_passes_on_the_complete_set_without_agents(self):
        rc, out = check_sh(self.complete(), SC_STRICT="1")
        self.assertEqual(rc, 0, out)
        self.assertEqual(last_line(out), "ALL CHECKS PASSED")

    def test_agents_file_is_demanded_only_with_strict_agents(self):
        t = self.complete()
        rc, out = check_sh(t, SC_STRICT="1", SC_STRICT_AGENTS="1")
        self.assertEqual(rc, 1, out)
        self.assertIn("strict: AGENTS.md is missing", out)
        tree({"AGENTS.md": "# Agents\n"}, root=t)
        self.assertEqual(check_sh(t, SC_STRICT="1", SC_STRICT_AGENTS="1")[0], 0)

    def test_strict_agents_alone_demands_nothing(self):
        rc, out = check_sh(code_tree(), SC_STRICT_AGENTS="1")
        self.assertEqual(rc, 0, out)


class Smoke(unittest.TestCase):
    def test_a_missing_checker_fails_the_smoke_step(self):
        t = code_tree()
        os.remove(os.path.join(t, "tools", "skill-craft", "skillcheck.py"))
        rc, out = check_sh(t)
        self.assertEqual(rc, 1, out)
        self.assertIn("smoke clean: checker or fixture missing", out)

    def test_a_clean_fixture_that_prints_a_finding_fails_the_smoke_step(self):
        t = code_tree()
        bad = os.path.join(REPO, "tests", "fixtures", "SK1", "demo-skill", "SKILL.md")
        with open(bad, encoding="utf-8") as f:
            text = f.read()
        tree({"tests/fixtures/clean/extra-skill/SKILL.md": text}, root=t)
        rc, out = check_sh(t)
        self.assertEqual(rc, 1, out)
        self.assertIn("smoke clean: expected no output and rc=0", out)

    def test_a_bad_fixture_that_no_longer_fails_fails_the_smoke_step(self):
        t = code_tree()
        shutil.rmtree(os.path.join(t, "tests", "fixtures", "SK6"))
        shutil.copytree(os.path.join(t, "tests", "fixtures", "clean"), os.path.join(t, "tests", "fixtures", "SK6"))
        rc, out = check_sh(t)
        self.assertEqual(rc, 1, out)
        self.assertIn("smoke SK6: expected one SK6 line and rc=1", out)

    def test_the_smoke_step_lists_every_rule_fixture(self):
        rc, out = check_sh(code_tree())
        for fid in ("clean", "SK1", "SK2", "SK3", "SK4", "SK5", "SK5-prefix", "SK6", "SK7", "SK8", "SK9"):
            self.assertIn(f"smoke {fid}: ok", out)
        self.assertIn("smoke split part-b.md: ok", out)
        self.assertIn("smoke split part-b-full.md: ok", out)


class Imports(unittest.TestCase):
    def test_fails_on_a_non_stdlib_import(self):
        rc, out = check_sh(code_tree({"scripts/extra.py": "import requests_not_stdlib\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("scripts/extra.py: requests_not_stdlib", out)

    def test_fails_on_syntax_newer_than_python_3_10(self):
        rc, out = check_sh(code_tree({"scripts/extra.py": "type X = int\n"}))
        self.assertEqual(rc, 1, out)
        self.assertIn("not valid for 3.10", out)


class Nesting(unittest.TestCase):
    def test_wd_nested_skips_the_unit_tests_and_says_so(self):
        rc, out = check_sh(code_tree())
        self.assertIn("skipped: this run is started by a test of check.sh itself", out)


if __name__ == "__main__":
    unittest.main()
