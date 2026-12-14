"""scripts/check.sh validates the skills and documents that exist now, passes when none exist,
and fails on a bad skill, a bad document or a leak. Each case runs a scratch tree built from the
code alone (never from the repository's skills, documents or charters)."""

import os
import shutil
import subprocess
import unittest

from .helpers import REPO, make_env, mkd

SENTENCE = "Tested on Hermes only; other targets follow the vendors' documented conventions and are untested."
GOOD_SKILL = "---\nname: {n}\ndescription: {d}\n---\n\n## When to Use\nInvented.\n"
OK_DESC = "Use when testing the check script."


def copy_repo():
    """A scratch project built from the code only: scripts, checker, fixtures, templates, installer.
    No skills, no documents, no charters: each test adds exactly what it needs."""
    dst = os.path.join(mkd("ct-copy-"), "p")
    for name in ("scripts", "install.py", "LICENSE", "NOTICE.md", "CHANGELOG.md"):
        src = os.path.join(REPO, name)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dst, name), ignore=shutil.ignore_patterns("__pycache__"))
        else:
            os.makedirs(dst, exist_ok=True)
            shutil.copy(src, os.path.join(dst, name))
    shutil.copytree(os.path.join(REPO, "tools"), os.path.join(dst, "tools"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.bak*", "skills", "roles"))
    return dst


def put(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def check_sh(root, **extra):
    env = make_env(CODE_TEAM_NESTED="1", **extra)
    p = subprocess.run(["bash", os.path.join(root, "scripts", "check.sh")], capture_output=True, timeout=240, env=env, cwd=root)
    return p.returncode, p.stdout.decode()


class CheckScript(unittest.TestCase):
    def test_passes_on_the_bare_code_tree(self):
        rc, out = check_sh(copy_repo())
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.rstrip().endswith("ALL CHECKS PASSED"), out[-300:])

    def test_passes_with_a_good_skill_and_a_good_document(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d=OK_DESC))
        put(r, "README.md", f"# Stub\n\n[doc](docs/A.md)\n\n```\n[x](missing.md)\n```\n\n{SENTENCE}\n")
        put(r, "docs/A.md", f"# A\n\n[up](../README.md#top)\n\n{SENTENCE}\n")
        rc, out = check_sh(r)
        self.assertEqual(rc, 0, out)
        self.assertIn("skills: 1 found; ok", out)
        self.assertIn("docs: 2 present", out)
        self.assertIn("installed 1 of 1 skill(s)", out)

    def test_a_skill_whose_name_is_not_its_folder_fails(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-other", d=OK_DESC))
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("is not the folder name", out)

    def test_a_description_over_60_characters_fails(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d="Use when " + "x" * 52))
        self.assertEqual(check_sh(r)[0], 1)
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d="Use when " + "x" * 51))
        self.assertEqual(check_sh(r)[0], 0)

    def test_a_description_not_starting_use_when_fails(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d="Helps with things."))
        self.assertEqual(check_sh(r)[0], 1)

    def test_an_unquoted_description_with_a_colon_fails(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d="Use when a: b happens."))
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("YAML would misread", out)

    def test_a_skill_without_frontmatter_fails(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", "# no frontmatter\n")
        self.assertEqual(check_sh(r)[0], 1)

    def test_a_document_without_the_sentence_fails(self):
        r = copy_repo()
        put(r, "docs/A.md", "# A\n\nNothing here.\n")
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("lacks the tested-on sentence", out)

    def test_the_sentence_split_over_two_lines_fails(self):
        r = copy_repo()
        put(r, "docs/A.md", "# A\n\nTested on Hermes only; other targets follow\nthe vendors' documented conventions and are untested.\n")
        self.assertEqual(check_sh(r)[0], 1)

    def test_a_broken_relative_link_fails(self):
        r = copy_repo()
        put(r, "docs/A.md", f"# A\n\n[gone](NOPE.md)\n\n{SENTENCE}\n")
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("broken link NOPE.md", out)

    def test_the_roles_folder_may_be_absent_but_an_empty_charter_fails(self):
        r = copy_repo()
        self.assertFalse(os.path.exists(os.path.join(r, "tools/code-team/templates/roles")))
        rc, out = check_sh(r)
        self.assertEqual(rc, 0, out)
        self.assertIn("folder absent", out)
        put(r, "tools/code-team/templates/roles/scout.md", "A charter.\n")
        self.assertEqual(check_sh(r)[0], 0)
        put(r, "tools/code-team/templates/roles/builder.md", "\n")
        self.assertEqual(check_sh(r)[0], 1)

    def test_strict_mode_requires_the_whole_set(self):
        r = copy_repo()
        put(r, "tools/code-team/skills/code-stub/SKILL.md", GOOD_SKILL.format(n="code-stub", d=OK_DESC))
        rc, out = check_sh(r, CODE_TEAM_STRICT="1")
        self.assertEqual(rc, 1)
        self.assertIn("strict: expected 9 skills, found 1", out)
        self.assertIn("strict: README.md is missing", out)
        put(r, "README.md", f"# Stub\n\n{SENTENCE}\n")
        rc, out = check_sh(r, CODE_TEAM_STRICT="1")
        self.assertEqual(rc, 1)
        self.assertNotIn("strict: README.md is missing", out)
        self.assertIn("strict: expected 9 skills, found 1", out)

    def test_a_private_address_in_the_tree_fails_the_scan(self):
        r = copy_repo()
        put(r, "docs/A.md", f"# A\n\nhost 192.168.{1}.5\n\n{SENTENCE}\n")
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("private IPv4 address", out)

    def test_a_terms_file_named_by_it_terms_file_is_used(self):
        r = copy_repo()
        terms = os.path.join(mkd("ct-terms-"), "t.txt")
        with open(terms, "w") as f:
            f.write("zebra\n")
        put(r, "docs/A.md", f"# A\n\nzebra\n\n{SENTENCE}\n")
        rc, out = check_sh(r, CODE_TERMS_FILE=terms)
        self.assertEqual(rc, 1)
        self.assertIn("forbidden term", out)

    def test_a_stray_backup_file_fails_hygiene(self):
        r = copy_repo()
        put(r, "docs/old.md.bak", "x\n")
        self.assertEqual(check_sh(r)[0], 1)

    def test_a_bad_fixture_that_prints_a_second_rule_fails(self):
        r = copy_repo()
        p = os.path.join(r, "tools/code-team/tests/fixtures/bad/B6-weakened-BUILD.md")
        with open(p, encoding="utf-8") as f:
            text = f.read().replace("Pushed: no", "Pushed: yes")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("B6-weakened-BUILD.md: expected exit 1 and only B6", out)

    def test_a_missing_bad_fixture_for_a_rule_fails(self):
        r = copy_repo()
        os.remove(os.path.join(r, "tools/code-team/tests/fixtures/bad/R5-source-RECON.md"))
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("no bad fixture for rule R5", out)

    def test_a_missing_bad_pair_for_V6_fails(self):
        r = copy_repo()
        shutil.rmtree(os.path.join(r, "tools/code-team/tests/fixtures/bad-pairs/V6-same-person"))
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("no bad pair for rule V6", out)

    def test_a_template_that_passes_the_checker_fails(self):
        r = copy_repo()
        shutil.copy(os.path.join(r, "tools/code-team/tests/fixtures/good/T1-minimal-GATE.md"),
                    os.path.join(r, "tools/code-team/templates/gate.md"))
        rc, out = check_sh(r)
        self.assertEqual(rc, 1)
        self.assertIn("gate template: expected FAIL and exit 1", out)

    def test_a_stray_report_file_fails_hygiene(self):
        r = copy_repo()
        put(r, "report.md", "x\n")
        self.assertEqual(check_sh(r)[0], 1)


if __name__ == "__main__":
    unittest.main()
