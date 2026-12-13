"""Installer tests: the CA6 round trip, run hermetically (HOME and XDG_* in a temp dir)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
INSTALL = os.path.join(REPO, "install.py")
SKILLS = ["delegation-coordinator", "delegation-lead", "delegation-fit"]


def make_env():
    return {
        "HOME": tempfile.mkdtemp(prefix="dg-home-"),
        "XDG_CONFIG_HOME": tempfile.mkdtemp(prefix="dg-xdgc-"),
        "XDG_DATA_HOME": tempfile.mkdtemp(prefix="dg-xdg-"),
        "TMPDIR": tempfile.mkdtemp(prefix="dg-tmp-"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
    }


def run_install(*args, env=None):
    env = env or make_env()
    p = subprocess.run([sys.executable, "-I", "-B", INSTALL, *args],
                       capture_output=True, timeout=60, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def files_under(root):
    out = []
    for d, _, names in os.walk(root):
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), root))
    return sorted(out)


def skill_path(prefix, name):
    return os.path.join(prefix, ".hermes", "skills", name, "SKILL.md")


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.env = make_env()
        self.prefix = os.path.join(self.env["HOME"], "prefix")
        self.base = ["--target", "hermes", "--prefix", self.prefix]

    def run_(self, *extra):
        return run_install(*self.base, *extra, env=self.env)

    def test_dry_run_writes_nothing_and_lists_three_skills(self):
        rc, out, err = self.run_("--dry-run", "--yes")
        self.assertEqual(rc, 0, (out, err))
        self.assertIn("(dry run)", out)
        for name in SKILLS:
            self.assertIn(f"skills/{name}/SKILL.md", out)
        self.assertEqual(files_under(self.prefix) if os.path.isdir(self.prefix) else [], [])

    def test_install_writes_three_skills_and_a_manifest(self):
        rc, out, err = self.run_("--yes")
        self.assertEqual(rc, 0, (out, err))
        found = [f for f in files_under(self.prefix) if f.endswith("SKILL.md")]
        self.assertEqual(sorted(found), sorted(f".hermes/skills/{n}/SKILL.md" for n in SKILLS))
        manifests = [f for f in files_under(self.prefix) if f.startswith("manifest")]
        self.assertGreaterEqual(len(manifests), 1)
        with open(os.path.join(self.prefix, "manifest-delegation.json")) as f:
            self.assertEqual(json.load(f)["skills"], {n: n for n in SKILLS})

    def test_second_install_prints_unchanged_for_each_skill(self):
        self.run_("--yes")
        rc, out, err = self.run_("--yes")
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(sum(1 for l in out.splitlines() if "UNCHANGED" in l), 3, out)

    def test_modified_skill_is_left_alone_and_alt_is_installed(self):
        self.run_("--yes")
        mine = skill_path(self.prefix, "delegation-coordinator")
        with open(mine, "a") as f:
            f.write("my own line\n")
        rc, out, err = self.run_()
        self.assertEqual(rc, 0, (out, err))
        self.assertIn("left alone", out)
        self.assertIn("delegation-coordinator-alt", out)
        self.assertEqual(sum(1 for l in out.splitlines() if "UNCHANGED" in l), 2, out)
        self.assertTrue(os.path.isfile(skill_path(self.prefix, "delegation-coordinator-alt")))
        with open(mine) as f:
            self.assertTrue(f.read().endswith("my own line\n"))

    def test_alt_install_is_stable_on_the_next_run(self):
        self.run_("--yes")
        with open(skill_path(self.prefix, "delegation-lead"), "a") as f:
            f.write("edit\n")
        self.run_()
        rc, out, _ = self.run_()
        self.assertEqual(rc, 0)
        self.assertEqual(sum(1 for l in out.splitlines() if "UNCHANGED" in l), 3, out)

    def test_uninstall_keeps_modified_then_yes_removes_everything(self):
        self.run_("--yes")
        mine = skill_path(self.prefix, "delegation-coordinator")
        with open(mine, "a") as f:
            f.write("my own line\n")
        self.run_()  # installs the -alt copy; it is in the manifest
        rc, out, err = self.run_("--uninstall")
        self.assertEqual(rc, 0, (out, err))
        keep = [l for l in out.splitlines() if l.startswith("KEEP")]
        self.assertEqual(len(keep), 1, out)
        self.assertIn("modified since install", keep[0])
        self.assertIn("delegation-coordinator/SKILL.md", keep[0])
        self.assertTrue(os.path.isfile(mine))
        self.assertFalse(os.path.exists(skill_path(self.prefix, "delegation-lead")))
        rc, out, err = self.run_("--uninstall", "--yes")
        self.assertEqual(rc, 0, (out, err))
        self.assertEqual(files_under(self.prefix) if os.path.isdir(self.prefix) else [], [])

    def test_uninstall_without_install_is_a_no_op(self):
        rc, out, _ = self.run_("--uninstall", "--yes")
        self.assertEqual(rc, 0)
        self.assertIn("nothing to uninstall", out)

    def test_unmodified_skill_is_updated_when_the_source_changes(self):
        self.run_("--yes")
        path = skill_path(self.prefix, "delegation-fit")
        manifest = os.path.join(self.prefix, "manifest-delegation.json")
        with open(manifest) as f:
            data = json.load(f)
        # Pretend an older release was installed: older bytes on disk, matching hash in the manifest.
        import hashlib
        old = b"older release\n"
        with open(path, "wb") as f:
            f.write(old)
        for e in data["files"]:
            if e["path"].endswith("delegation-fit/SKILL.md"):
                e["sha256"] = hashlib.sha256(old).hexdigest()
        with open(manifest, "w") as f:
            json.dump(data, f)
        rc, out, _ = self.run_()
        self.assertEqual(rc, 0, out)
        self.assertIn("UPDATE", out)
        self.assertFalse(os.path.exists(skill_path(self.prefix, "delegation-fit-alt")))

    def test_help_says_alt_copy_goes_with_uninstall_yes(self):
        rc, out, _ = run_install("--help")
        self.assertEqual(rc, 0)
        self.assertIn("-alt", out)
        self.assertIn("--uninstall --yes", out)

    def test_real_home_is_never_touched_with_a_prefix(self):
        self.run_("--yes")
        self.run_("--uninstall", "--yes")
        self.assertEqual(files_under(self.env["HOME"]), [])
        self.assertEqual(files_under(self.env["XDG_DATA_HOME"]), [])

    def test_unreadable_manifest_refuses_to_touch_anything(self):
        os.makedirs(self.prefix)
        with open(os.path.join(self.prefix, "manifest-delegation.json"), "w") as f:
            f.write("not json")
        rc, out, err = self.run_("--yes")
        self.assertEqual(rc, 2)
        self.assertIn("refusing", err)


if __name__ == "__main__":
    unittest.main()
