"""install.py: the two skills only; dry run, install, idempotence, -alt fallback, KEEP, uninstall."""

import hashlib
import os
import subprocess
import sys
import unittest

from .helpers import REPO, make_env, mkd

INSTALL = os.path.join(REPO, "install.py")


def inst(prefix, *args, env=None):
    p = subprocess.run([sys.executable, "-I", "-B", INSTALL, "--target", "hermes", "--prefix", prefix, *args],
                       capture_output=True, timeout=60, env=env or make_env())
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def files(root):
    return sorted(os.path.relpath(os.path.join(d, n), root) for d, _, ns in os.walk(root) for n in ns)


def skill(prefix, name):
    return os.path.join(prefix, ".hermes", "skills", name, "SKILL.md")


class Installer(unittest.TestCase):
    def setUp(self):
        self.prefix = mkd("ms-prefix-")

    def test_dry_run_with_yes_leaves_no_file(self):
        rc, out, err = inst(self.prefix, "--dry-run", "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files(self.prefix), [])

    def test_install_writes_two_skills_and_a_manifest(self):
        rc, out, err = inst(self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files(self.prefix), [".hermes/skills/mcp-fit/SKILL.md",
                                              ".hermes/skills/mcp-provision/SKILL.md",
                                              "manifest-mcp-stack.json"])

    def test_second_run_prints_unchanged_twice(self):
        inst(self.prefix, "--yes")
        rc, out, err = inst(self.prefix, "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(out.count("UNCHANGED"), 2)

    def test_an_edited_skill_is_left_alone_and_the_new_one_goes_to_alt(self):
        inst(self.prefix, "--yes")
        edited = skill(self.prefix, "mcp-fit")
        with open(edited, "a", encoding="utf-8") as f:
            f.write("my own line\n")
        digest = hashlib.sha256(open(edited, "rb").read()).hexdigest()
        rc, out, err = inst(self.prefix)
        self.assertEqual(rc, 0, err)
        self.assertIn("mcp-fit-alt", out)
        self.assertTrue(os.path.isfile(skill(self.prefix, "mcp-fit-alt")))
        self.assertEqual(hashlib.sha256(open(edited, "rb").read()).hexdigest(), digest)

    def test_a_mcp_provision_collision_goes_to_its_own_alt(self):
        inst(self.prefix, "--yes")
        with open(skill(self.prefix, "mcp-provision"), "a", encoding="utf-8") as f:
            f.write("edit\n")
        rc, out, err = inst(self.prefix)
        self.assertIn("mcp-provision-alt", out)
        self.assertTrue(os.path.isfile(skill(self.prefix, "mcp-provision-alt")))

    def test_uninstall_keeps_an_edited_file_and_prints_keep(self):
        inst(self.prefix, "--yes")
        edited = skill(self.prefix, "mcp-fit")
        with open(edited, "a", encoding="utf-8") as f:
            f.write("my own line\n")
        rc, out, err = inst(self.prefix, "--uninstall")
        self.assertEqual(rc, 0, err)
        self.assertIn("KEEP", out)
        self.assertTrue(os.path.isfile(edited))
        self.assertFalse(os.path.exists(skill(self.prefix, "mcp-provision")))

    def test_uninstall_with_yes_leaves_no_file_including_alt_copies(self):
        inst(self.prefix, "--yes")
        with open(skill(self.prefix, "mcp-fit"), "a", encoding="utf-8") as f:
            f.write("edit\n")
        inst(self.prefix)                        # creates mcp-fit-alt
        rc, out, err = inst(self.prefix, "--uninstall", "--yes")
        self.assertEqual(rc, 0, err)
        self.assertEqual(files(self.prefix), [])

    def test_it_never_touches_a_config_file_under_the_home(self):
        home = mkd("ms-home-")
        cfg = os.path.join(home, ".hermes", "config.yaml")
        os.makedirs(os.path.dirname(cfg))
        with open(cfg, "w", encoding="utf-8") as f:
            f.write("mcp_servers: {}\n")
        before = hashlib.sha256(open(cfg, "rb").read()).hexdigest()
        env = make_env(HOME=home)
        inst(self.prefix, "--yes", env=env)
        inst(self.prefix, "--uninstall", "--yes", env=env)
        self.assertEqual(hashlib.sha256(open(cfg, "rb").read()).hexdigest(), before)

    def test_unknown_target_is_a_usage_error(self):
        p = subprocess.run([sys.executable, "-I", "-B", INSTALL, "--target", "nope"], capture_output=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
