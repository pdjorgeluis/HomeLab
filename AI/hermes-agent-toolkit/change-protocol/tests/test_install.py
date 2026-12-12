import json
import os
import shutil
import subprocess
import sys
import unittest

from tests.support import Sandbox, put

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(REPO, "install.py")


def tree(root):
    out = []
    for d, _, names in os.walk(root):
        out += [os.path.relpath(os.path.join(d, n), root) for n in names]
    return sorted(out)


class InstallBase(Sandbox):
    def setUp(self):
        super().setUp()
        self.prefix = os.path.join(self.dir, "prefix", "nested")  # does not exist yet

    def inst(self, *args, script=INSTALL, **extra):
        return self.run_script(script, *args, **extra)

    def files(self):
        return tree(self.prefix) if os.path.isdir(self.prefix) else []

    def copy_repo_with_example(self):
        """A private copy of the source tree that also holds an example folder."""
        src = os.path.join(self.dir, "src")
        shutil.copytree(REPO, src, ignore=shutil.ignore_patterns(
            ".git", "__pycache__", "tests", "example"))
        put(os.path.join(src, "tools", "changeprotocol", "example", "CHANGELOG.md"), "# demo\n")
        put(os.path.join(src, "tools", "changeprotocol", "example", "runbooks", "demo.md"), "# demo\n")
        return os.path.join(src, "install.py")


class ContentTests(InstallBase):
    def test_installs_checker_templates_license_and_skill(self):
        rc, out, err = self.inst("--target", "hermes", "--prefix", self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        files = self.files()
        for rel in ("LICENSE", "tools/changeprotocol/chgcheck.py",
                    "tools/changeprotocol/templates/changelog-entry.md",
                    "tools/changeprotocol/templates/rollback-runbook.md",
                    ".hermes/skills/change-protocol/SKILL.md", ".cp-manifest.json"):
            self.assertIn(rel, files)
        self.assertFalse([f for f in files if "tests" in f.split("/") or f.endswith(".pyc")])

    def test_works_without_an_example_folder(self):
        script = self.copy_repo_with_example()
        shutil.rmtree(os.path.join(os.path.dirname(script), "tools", "changeprotocol", "example"))
        rc, _, err = self.inst("--prefix", self.prefix, "--yes", script=script)
        self.assertEqual(rc, 0, err)
        self.assertFalse([f for f in self.files() if "example" in f])
        self.assertEqual(self.inst("--uninstall", "--prefix", self.prefix, script=script)[0], 0)
        self.assertEqual(self.files(), [])

    def test_installs_the_example_folder_when_present_and_uninstall_removes_it(self):
        script = self.copy_repo_with_example()
        rc, _, err = self.inst("--prefix", self.prefix, "--yes", script=script)
        self.assertEqual(rc, 0, err)
        files = self.files()
        self.assertIn("tools/changeprotocol/example/CHANGELOG.md", files)
        self.assertIn("tools/changeprotocol/example/runbooks/demo.md", files)
        self.assertEqual(self.inst("--uninstall", "--prefix", self.prefix, script=script)[0], 0)
        self.assertEqual(self.files(), [])
        self.assertFalse(os.path.exists(os.path.join(self.prefix, "tools")))

    def test_skill_gets_the_install_root_substituted(self):
        self.inst("--target", "hermes", "--prefix", self.prefix, "--yes")
        with open(os.path.join(self.prefix, ".hermes", "skills", "change-protocol", "SKILL.md")) as f:
            text = f.read()
        self.assertIn(self.prefix, text)
        self.assertNotIn("{{CP_ROOT}}", text)
        self.assertTrue(text.startswith("---\nname: change-protocol\n"))

    def test_installed_checker_runs_from_the_prefix(self):
        self.inst("--prefix", self.prefix, "--yes")
        bad = os.path.join(self.work, "e.md")
        put(bad, "nothing\n")
        rc, out, _ = self.run_script(os.path.join(self.prefix, "tools", "changeprotocol", "chgcheck.py"),
                                     "--kind", "entry", bad)
        self.assertEqual(rc, 1)
        self.assertIn("RESULT: INVALID", out)


class TargetTests(InstallBase):
    def test_skill_targets_write_a_skill_folder_named_change_protocol(self):
        for target, rel in (("hermes", ".hermes/skills/change-protocol/SKILL.md"),
                            ("claude-code", ".claude/skills/change-protocol/SKILL.md")):
            prefix = os.path.join(self.dir, "p-" + target)
            self.assertEqual(self.inst("--target", target, "--prefix", prefix, "--yes")[0], 0)
            self.assertTrue(os.path.isfile(os.path.join(prefix, *rel.split("/"))), target)

    def test_snippet_targets_write_an_untested_labelled_snippet(self):
        for target, rel in (("codex", ".codex/change-protocol.md"),
                            ("opencode", ".config/opencode/change-protocol.md"),
                            ("generic", "change-protocol-AGENTS.md")):
            prefix = os.path.join(self.dir, "p-" + target)
            self.assertEqual(self.inst("--target", target, "--prefix", prefix, "--yes")[0], 0)
            with open(os.path.join(prefix, *rel.split("/"))) as f:
                text = f.read()
            self.assertIn("Tested on Hermes only", text)
            self.assertIn("chgcheck.py", text)

    def test_unknown_target_rejected(self):
        rc, _, _ = self.inst("--target", "antigravity", "--prefix", self.prefix)
        self.assertEqual(rc, 2)
        self.assertEqual(self.files(), [])

    def test_existing_instruction_file_never_edited(self):
        agents = os.path.join(self.prefix, ".codex", "AGENTS.md")
        put(agents, "MY RULES")
        self.inst("--target", "codex", "--prefix", self.prefix, "--yes")
        with open(agents) as f:
            self.assertEqual(f.read(), "MY RULES")

    def test_without_prefix_uses_xdg_data_home_and_home_not_real_home(self):
        data = os.path.join(self.dir, "xdg-data")
        rc, _, err = self.inst("--target", "hermes", "--yes", XDG_DATA_HOME=data)
        self.assertEqual(rc, 0, err)
        self.assertTrue(os.path.exists(os.path.join(data, "change-protocol", "tools", "changeprotocol", "chgcheck.py")))
        self.assertTrue(os.path.exists(os.path.join(self.home, ".hermes", "skills", "change-protocol", "SKILL.md")))


class SafetyTests(InstallBase):
    def test_dry_run_writes_nothing(self):
        rc, out, _ = self.inst("--target", "hermes", "--prefix", self.prefix, "--dry-run", "--yes")
        self.assertEqual(rc, 0)
        self.assertIn("(dry run)", out)
        self.assertFalse(os.path.exists(self.prefix))
        self.assertEqual(os.listdir(self.home), [])

    def test_changed_file_is_skipped_without_yes_and_backed_up_with_it(self):
        self.inst("--prefix", self.prefix, "--yes")
        target = os.path.join(self.prefix, "tools", "changeprotocol", "chgcheck.py")
        put(target, "# my local edit\n")
        rc, out, _ = self.inst("--prefix", self.prefix)
        self.assertEqual(rc, 1)
        self.assertIn("SKIP", out)
        with open(target) as f:
            self.assertEqual(f.read(), "# my local edit\n")
        rc, _, _ = self.inst("--prefix", self.prefix, "--yes")
        self.assertEqual(rc, 0)
        baks = [f for f in os.listdir(os.path.dirname(target)) if f.startswith("chgcheck.py.bak-")]
        self.assertEqual(len(baks), 1)
        with open(os.path.join(os.path.dirname(target), baks[0])) as f:
            self.assertEqual(f.read(), "# my local edit\n")

    def test_install_twice_is_idempotent(self):
        self.inst("--prefix", self.prefix, "--yes")
        before = self.files()
        rc, out, _ = self.inst("--prefix", self.prefix)
        self.assertEqual(rc, 0)
        self.assertNotIn("WRITE", out)
        self.assertIn("UNCHANGED", out)
        self.assertEqual(self.files(), before)

    def test_corrupt_manifest_refuses(self):
        put(os.path.join(self.prefix, ".cp-manifest.json"), "{not json")
        rc, _, err = self.inst("--prefix", self.prefix, "--yes")
        self.assertEqual(rc, 2)
        self.assertIn("manifest", err)


class UninstallTests(InstallBase):
    def test_round_trip_leaves_zero_files(self):
        self.inst("--target", "hermes", "--prefix", self.prefix, "--yes")
        self.assertGreater(len(self.files()), 5)
        rc, _, _ = self.inst("--uninstall", "--prefix", self.prefix)
        self.assertEqual(rc, 0)
        self.assertEqual(self.files(), [])

    def test_manifest_lists_every_file_written(self):
        self.inst("--target", "hermes", "--prefix", self.prefix, "--yes")
        with open(os.path.join(self.prefix, ".cp-manifest.json")) as f:
            listed = sorted(os.path.relpath(e["path"], self.prefix) for e in json.load(f)["files"])
        self.assertEqual(listed, [f for f in self.files() if f != ".cp-manifest.json"])

    def test_removes_only_manifest_files(self):
        self.inst("--prefix", self.prefix, "--yes")
        put(os.path.join(self.prefix, "tools", "changeprotocol", "notes.txt"), "mine")
        put(os.path.join(self.prefix, "keep.md"), "mine too")
        self.inst("--uninstall", "--prefix", self.prefix)
        self.assertEqual(self.files(), ["keep.md", "tools/changeprotocol/notes.txt"])

    def test_removes_pycache_written_by_running_the_installed_checker(self):
        self.inst("--prefix", self.prefix, "--yes")
        cache = os.path.join(self.prefix, "tools", "changeprotocol", "__pycache__")
        put(os.path.join(cache, "chgcheck.cpython-314.pyc"), "x")
        self.assertEqual(self.inst("--uninstall", "--prefix", self.prefix)[0], 0)
        self.assertEqual(self.files(), [])

    def test_keeps_modified_file_without_yes(self):
        self.inst("--prefix", self.prefix, "--yes")
        target = os.path.join(self.prefix, "tools", "changeprotocol", "templates", "changelog-entry.md")
        put(target, "edited by me")
        rc, out, _ = self.inst("--uninstall", "--prefix", self.prefix)
        self.assertEqual(rc, 1)
        self.assertIn("KEEP", out)
        self.assertTrue(os.path.exists(target))
        self.assertEqual(self.inst("--uninstall", "--prefix", self.prefix, "--yes")[0], 0)
        self.assertEqual(self.files(), [])

    def test_dry_run_removes_nothing(self):
        self.inst("--prefix", self.prefix, "--yes")
        before = self.files()
        rc, out, _ = self.inst("--uninstall", "--dry-run", "--prefix", self.prefix)
        self.assertIn("REMOVE", out)
        self.assertEqual(self.files(), before)

    def test_without_manifest_is_a_noop(self):
        put(os.path.join(self.prefix, "x.txt"), "x")
        rc, out, _ = self.inst("--uninstall", "--prefix", self.prefix)
        self.assertEqual(rc, 0)
        self.assertIn("nothing to uninstall", out)
        self.assertEqual(self.files(), ["x.txt"])

    def test_target_files_in_home_are_removed_and_siblings_kept(self):
        data = os.path.join(self.dir, "xdg-data")
        sibling = os.path.join(self.home, ".hermes", "skills", "other", "SKILL.md")
        put(sibling, "other skill")
        self.inst("--target", "hermes", "--yes", XDG_DATA_HOME=data)
        self.inst("--uninstall", XDG_DATA_HOME=data)
        self.assertTrue(os.path.exists(sibling))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".hermes", "skills", "change-protocol")))


if __name__ == "__main__":
    unittest.main()
