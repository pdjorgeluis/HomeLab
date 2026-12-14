"""install.py: discovers skills, installs only skill files; dry run, round trip, -alt fallback, KEEP, uninstall.

The round trip runs on a hermetic copy of the installer beside two invented stub skills, so it
does not depend on how many real skills the project holds at the moment."""

import glob
import hashlib
import os
import shutil
import subprocess
import sys
import unittest

from .helpers import REPO, files_under, make_env, mkd

REAL_INSTALL = os.path.join(REPO, "install.py")
STUB = "---\nname: {n}\ndescription: Use when testing the installer with an invented skill.\n---\n\n# {n}\n\nInvented stub.\n"


def make_repo(*names, extra=None):
    """A scratch project: a copy of install.py and tools/code-team/skills/<name>/SKILL.md for each name."""
    root = mkd("ct-repo-")
    shutil.copy(REAL_INSTALL, os.path.join(root, "install.py"))
    for n in names:
        d = os.path.join(root, "tools", "code-team", "skills", n)
        os.makedirs(d)
        with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write(STUB.format(n=n))
    for rel, text in (extra or {}).items():
        p = os.path.join(root, "tools", "code-team", "skills", rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
    return root


def inst(repo, prefix, *args, env=None):
    p = subprocess.run([sys.executable, "-I", "-B", os.path.join(repo, "install.py"), "--target", "hermes", "--prefix", prefix, *args],
                       capture_output=True, timeout=60, env=env or make_env())
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def skill(prefix, name):
    return os.path.join(prefix, ".hermes", "skills", name, "SKILL.md")


class Installer(unittest.TestCase):
    def setUp(self):
        self.repo = make_repo("code-stub-one", "code-stub-two")
        self.prefix = mkd("ct-prefix-")

    def test_dry_run_with_yes_leaves_no_file(self):
        rc, out, err = inst(self.repo, self.prefix, "--dry-run", "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), [])
        self.assertIn("WRITE", out)

    def test_install_writes_the_discovered_skills_and_a_manifest_only(self):
        rc, out, err = inst(self.repo, self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), [".hermes/skills/code-stub-one/SKILL.md",
                                                    ".hermes/skills/code-stub-two/SKILL.md",
                                                    "manifest-code-team.json"])

    def test_skills_are_discovered_not_listed(self):
        repo = make_repo("code-stub-one", "code-stub-two", "code-stub-three", "code-stub-four")
        rc, out, err = inst(repo, self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(len([f for f in files_under(self.prefix) if f.endswith("SKILL.md")]), 4)

    def test_only_skill_md_is_copied_and_folders_without_it_are_ignored(self):
        repo = make_repo("code-stub-one", extra={"code-stub-one/notes.md": "not installed\n", "not-a-skill/README.md": "x\n",
                                               "Bad Name/SKILL.md": STUB.format(n="Bad Name")})
        rc, out, err = inst(repo, self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), [".hermes/skills/code-stub-one/SKILL.md", "manifest-code-team.json"])

    def test_no_skills_found_installs_nothing_and_says_so(self):
        repo = make_repo()
        rc, out, err = inst(repo, self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertIn("no skills found", err)
        self.assertEqual(files_under(self.prefix), [])

    def test_second_run_prints_unchanged_per_skill(self):
        inst(self.repo, self.prefix, "--yes")
        rc, out, err = inst(self.repo, self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(out.count("UNCHANGED"), 2)

    def test_an_edited_skill_is_left_alone_and_the_new_one_goes_to_alt(self):
        inst(self.repo, self.prefix, "--yes")
        edited = skill(self.prefix, "code-stub-one")
        with open(edited, "a", encoding="utf-8") as f:
            f.write("my own line\n")
        with open(edited, "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()
        rc, out, err = inst(self.repo, self.prefix)
        self.assertEqual(rc, 0, err)
        self.assertIn("code-stub-one-alt", out)
        self.assertTrue(os.path.isfile(skill(self.prefix, "code-stub-one-alt")))
        with open(edited, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), digest)

    def test_a_foreign_file_with_the_same_name_is_not_overwritten(self):
        os.makedirs(os.path.dirname(skill(self.prefix, "code-stub-two")))
        with open(skill(self.prefix, "code-stub-two"), "w", encoding="utf-8") as f:
            f.write("someone else's skill\n")
        rc, out, err = inst(self.repo, self.prefix)
        self.assertEqual(rc, 0, err)
        self.assertIn("NAME COLLISION", out)
        with open(skill(self.prefix, "code-stub-two"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "someone else's skill\n")
        self.assertTrue(os.path.isfile(skill(self.prefix, "code-stub-two-alt")))

    def test_a_copy_this_installer_wrote_and_nobody_edited_is_updated_in_place(self):
        inst(self.repo, self.prefix, "--yes")
        src = os.path.join(self.repo, "tools", "code-team", "skills", "code-stub-one", "SKILL.md")
        with open(src, "a", encoding="utf-8") as f:
            f.write("a newer line\n")
        rc, out, err = inst(self.repo, self.prefix)
        self.assertEqual(rc, 0, err)
        self.assertIn("UPDATE", out)
        self.assertFalse(os.path.exists(skill(self.prefix, "code-stub-one-alt")))
        with open(skill(self.prefix, "code-stub-one"), encoding="utf-8") as f:
            self.assertIn("a newer line", f.read())

    def test_uninstall_keeps_an_edited_file_and_prints_keep(self):
        inst(self.repo, self.prefix, "--yes")
        edited = skill(self.prefix, "code-stub-one")
        with open(edited, "a", encoding="utf-8") as f:
            f.write("my own line\n")
        rc, out, err = inst(self.repo, self.prefix, "--uninstall")
        self.assertEqual(rc, 0, err)
        self.assertIn("KEEP", out)
        self.assertTrue(os.path.isfile(edited))
        self.assertFalse(os.path.exists(skill(self.prefix, "code-stub-two")))

    def test_uninstall_leaves_no_file_including_alt_copies(self):
        inst(self.repo, self.prefix, "--yes")
        with open(skill(self.prefix, "code-stub-one"), "a", encoding="utf-8") as f:
            f.write("edit\n")
        inst(self.repo, self.prefix)                      # creates code-stub-one-alt
        rc, out, err = inst(self.repo, self.prefix, "--uninstall", "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), [])
        self.assertEqual([d for d, _, _ in os.walk(self.prefix) if d != self.prefix], [])    # folders removed too

    def test_plain_uninstall_of_an_untouched_install_leaves_no_file(self):
        inst(self.repo, self.prefix, "--yes")
        rc, out, err = inst(self.repo, self.prefix, "--uninstall")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), [])

    def test_uninstall_dry_run_removes_nothing(self):
        inst(self.repo, self.prefix, "--yes")
        before = files_under(self.prefix)
        rc, out, err = inst(self.repo, self.prefix, "--uninstall", "--dry-run", "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files_under(self.prefix), before)

    def test_uninstall_with_no_manifest_is_a_harmless_message(self):
        rc, out, err = inst(self.repo, self.prefix, "--uninstall")
        self.assertEqual(rc, 0, err)
        self.assertIn("nothing to uninstall", out)

    def test_a_broken_manifest_refuses_to_touch_anything(self):
        inst(self.repo, self.prefix, "--yes")
        with open(os.path.join(self.prefix, "manifest-code-team.json"), "w") as f:
            f.write("{not json")
        before = files_under(self.prefix)
        rc, out, err = inst(self.repo, self.prefix, "--uninstall", "--yes")
        self.assertEqual(rc, 2)
        self.assertEqual(files_under(self.prefix), before)

    def test_it_never_touches_a_config_file_under_the_home(self):
        home = mkd("ct-home-")
        cfg = os.path.join(home, ".hermes", "config.yaml")
        os.makedirs(os.path.dirname(cfg))
        with open(cfg, "w", encoding="utf-8") as f:
            f.write("model: example\n")
        with open(cfg, "rb") as f:
            before = hashlib.sha256(f.read()).hexdigest()
        env = make_env(HOME=home)
        inst(self.repo, self.prefix, "--yes", env=env)
        inst(self.repo, self.prefix, "--uninstall", "--yes", env=env)
        with open(cfg, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), before)
        self.assertEqual(files_under(home), [".hermes/config.yaml"])

    def test_other_targets_use_their_own_folders(self):
        for target, folder in (("claude-code", ".claude/skills"), ("codex", ".codex/code-team"),
                               ("opencode", ".config/opencode/code-team"), ("generic", "code-team")):
            with self.subTest(target):
                prefix = mkd("ct-prefix-")
                p = subprocess.run([sys.executable, "-I", "-B", os.path.join(self.repo, "install.py"), "--target", target,
                                    "--prefix", prefix, "--yes"], capture_output=True, env=make_env())
                self.assertEqual(p.returncode, 0, p.stderr)
                self.assertTrue(os.path.isfile(os.path.join(prefix, folder, "code-stub-one", "SKILL.md")))

    def test_unknown_target_is_a_usage_error(self):
        p = subprocess.run([sys.executable, "-I", "-B", REAL_INSTALL, "--target", "nope"], capture_output=True)
        self.assertEqual(p.returncode, 2)

    def test_default_prefix_follows_xdg_data_home(self):
        env = make_env()
        p = subprocess.run([sys.executable, "-I", "-B", os.path.join(self.repo, "install.py"), "--target", "generic", "--yes"],
                           capture_output=True, env=env)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(os.path.isfile(os.path.join(env["XDG_DATA_HOME"], "code-team", "manifest-code-team.json")))


class RealTree(unittest.TestCase):
    def test_the_real_installer_finds_exactly_the_skills_in_the_tree(self):
        n = len(glob.glob(os.path.join(REPO, "tools", "code-team", "skills", "*", "SKILL.md")))
        prefix = mkd("ct-prefix-")
        rc, out, err = inst(REPO, prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(len([f for f in files_under(prefix) if f.endswith("SKILL.md")]), n)
        rc, out, err = inst(REPO, prefix, "--uninstall", "--yes")
        self.assertEqual(files_under(prefix), [])

    def test_the_installer_source_names_no_skill(self):
        with open(REAL_INSTALL, encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("code-build", src)
        self.assertNotIn("code-lead-lanes", src)


if __name__ == "__main__":
    unittest.main()
