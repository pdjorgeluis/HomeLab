"""D1: check.sh step 5 must not scan the history of a larger enclosing repository."""

import os
import shutil
import subprocess
import unittest

from tests.support import Sandbox, put

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = "".join
BAD = J(["see /ho", "me/", "someone/notes\n"])
GIT = ["git", "-c", "user.name=T", "-c", "user.email=" + J(["t", "@", "x.test"])]
NOTE = "scanned this project's files only"


class CheckStep5(Sandbox):
    def git(self, cwd, *args):
        p = subprocess.run(GIT + list(args), cwd=cwd, env=self.env(), capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)

    def copy_project(self, dest):
        shutil.copytree(REPO, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def bad_history(self, repo):
        put(os.path.join(repo, "old.txt"), BAD)
        self.git(repo, "add", "old.txt")
        self.git(repo, "commit", "-q", "-m", "old")
        self.git(repo, "rm", "-q", "old.txt")
        self.git(repo, "commit", "-q", "-m", "drop")

    def step5(self, proj):
        with open(os.path.join(proj, "scripts", "check.sh"), encoding="utf-8") as f:
            text = f.read()
        a, b = text.index('step "5'), text.index('step "6')
        script = ("set -u\ncd \"$1\"\nfail=0\nstep() { printf '== %s\\n' \"$1\"; }\n"
                  "bad() { printf 'FAILED: %s\\n' \"$1\"; fail=1; }\ntmp=$(mktemp -d)\n"
                  + text[a:b] + "exit $fail\n")
        p = subprocess.run(["bash", "-c", script, "x", proj], capture_output=True,
                           env=self.env(), timeout=120)
        return p.returncode, p.stdout.decode(), p.stderr.decode()

    def test_D1_inside_larger_repo_passes_with_note(self):
        outer = os.path.join(self.work, "outer")
        os.makedirs(outer)
        self.git(outer, "init", "-q")
        self.bad_history(outer)
        proj = os.path.join(outer, "sub", "change-protocol")
        self.copy_project(proj)
        rc, out, err = self.step5(proj)
        self.assertEqual(rc, 0, out + err)
        self.assertIn(NOTE, out)

    def test_D1_standalone_repo_still_fails_on_bad_history(self):
        proj = os.path.join(self.work, "solo")
        self.copy_project(proj)
        self.git(proj, "init", "-q")
        self.bad_history(proj)
        rc, out, err = self.step5(proj)
        self.assertEqual(rc, 1, out + err)
        self.assertNotIn(NOTE, out)


if __name__ == "__main__":
    unittest.main()
