import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
INSTALL = os.path.join(REPO, "install.py")


def make_env():
    return {
        "HOME": tempfile.mkdtemp(prefix="rb-home-"),
        "XDG_CONFIG_HOME": tempfile.mkdtemp(prefix="rb-xdgc-"),
        "XDG_DATA_HOME": tempfile.mkdtemp(prefix="rb-xdg-"),
        "TMPDIR": tempfile.mkdtemp(prefix="rb-tmp-"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
    }


def run_install(*args, env_extra=None):
    env = make_env()
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(
        [sys.executable, "-I", INSTALL, *args],
        capture_output=True, timeout=60, env=env,
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace"), env


def files_under(root):
    out = []
    if not os.path.isdir(root):
        return out
    for d, _, names in os.walk(root):
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), root))
    return sorted(out)


SKILLS = ["request-budget", "request-budget-claude", "request-budget-capped-tier"]


def skill_path(prefix, name):
    return os.path.join(prefix, ".hermes", "skills", name, "SKILL.md")


def new_prefix():
    return os.path.join(make_env()["HOME"], "prefix")


def read_manifest(prefix):
    with open(os.path.join(prefix, ".rb-manifest.json")) as f:
        return json.load(f)


class InstallTests(unittest.TestCase):
    def test_dry_run_writes_nothing_and_lists_three_skills(self):
        prefix = new_prefix()
        rc, out, err, _ = run_install("--target", "hermes", "--prefix",
                                      prefix, "--dry-run", "--yes")
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertIn("(dry run)", out)
        for name in SKILLS:
            self.assertIn(f"skills/{name}/SKILL.md", out)
        self.assertEqual(files_under(prefix), [])

    def test_install_writes_three_skill_files(self):
        prefix = new_prefix()
        rc, out, err, _ = run_install("--target", "hermes", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(sorted(f for f in files_under(prefix) if f.endswith("SKILL.md")),
                         sorted(f".hermes/skills/{n}/SKILL.md" for n in SKILLS))
        self.assertEqual(read_manifest(prefix)["skills"], {n: n for n in SKILLS})

    def test_second_install_is_unchanged_for_all_three(self):
        prefix = new_prefix()
        run_install("--target", "hermes", "--prefix", prefix)
        rc, out, err, _ = run_install("--target", "hermes", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("UNCHANGED"), 3, out)

    def test_every_skill_file_has_valid_frontmatter(self):
        import re
        for name in SKILLS:
            path = os.path.join(REPO, "tools", "request-budget", "skills", name, "SKILL.md")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertTrue(m, name)
            self.assertEqual(m.group(1), name)
            self.assertLessEqual(len(m.group(2)), 60, name)
            self.assertTrue(m.group(2).startswith("Use when "), name)
            self.assertIn("## When to Use", text)

    def test_name_collision_uses_documented_fallback_for_each_skill(self):
        for victim in SKILLS:
            with self.subTest(skill=victim):
                prefix = new_prefix()
                path = skill_path(prefix, victim)
                os.makedirs(os.path.dirname(path))
                with open(path, "w") as f:
                    f.write("existing different skill\n")
                rc, out, err, _ = run_install("--target", "hermes", "--prefix", prefix)
                self.assertEqual(rc, 0, (rc, out, err))
                self.assertIn("NAME COLLISION", out)
                self.assertIn(f"{victim}-alt", out)
                with open(path) as f:
                    self.assertEqual(f.read(), "existing different skill\n")
                expect = {n: n for n in SKILLS}
                expect[victim] = victim + "-alt"
                self.assertEqual(read_manifest(prefix)["skills"], expect)
                for used in expect.values():
                    self.assertTrue(os.path.exists(skill_path(prefix, used)), used)
                self.assertEqual(sum(1 for f in files_under(prefix) if f.endswith("-alt/SKILL.md")), 1)

    def test_uninstall_leaves_zero_files_and_keeps_foreign_skill(self):
        prefix = new_prefix()
        path = skill_path(prefix, "request-budget")
        os.makedirs(os.path.dirname(path))
        with open(path, "w") as f:
            f.write("existing different skill\n")
        run_install("--target", "hermes", "--prefix", prefix)
        rc, out, err, _ = run_install("--uninstall", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(files_under(prefix), [".hermes/skills/request-budget/SKILL.md"])

    def test_uninstall_leaves_zero_files(self):
        prefix = new_prefix()
        rc, out, err, _ = run_install("--target", "hermes", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertGreater(len(files_under(prefix)), 0)
        rc, out, err, _ = run_install("--uninstall", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(files_under(prefix), [])

    def test_uninstall_with_partly_present_files(self):
        prefix = new_prefix()
        run_install("--target", "hermes", "--prefix", prefix)
        os.remove(skill_path(prefix, "request-budget-claude"))
        os.remove(skill_path(prefix, "request-budget-capped-tier"))
        rc, out, err, _ = run_install("--uninstall", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(out.count("MISSING"), 2, out)
        self.assertEqual(files_under(prefix), [])

    def test_uninstall_dry_run_removes_nothing(self):
        prefix = new_prefix()
        run_install("--target", "hermes", "--prefix", prefix)
        before = files_under(prefix)
        rc, out, err, _ = run_install("--uninstall", "--prefix", prefix, "--dry-run")
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(files_under(prefix), before)

    def test_other_targets_write_one_folder_per_skill(self):
        prefix = new_prefix()
        rc, out, err, _ = run_install("--target", "generic", "--prefix", prefix)
        self.assertEqual(rc, 0, (rc, out, err))
        self.assertEqual(sorted(f for f in files_under(prefix) if f.endswith("SKILL.md")),
                         sorted(f"request-budget/{n}/SKILL.md" for n in SKILLS))


if __name__ == "__main__":
    unittest.main()
