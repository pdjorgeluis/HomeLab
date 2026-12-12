"""Shared test helpers: every test runs with HOME and XDG_* inside a temp dir."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="cp-test-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.home = os.path.join(self.dir, "home")
        self.work = os.path.join(self.dir, "work")
        for d in (self.home, self.work):
            os.makedirs(d)

    def env(self, **extra):
        e = {"HOME": self.home, "XDG_CONFIG_HOME": os.path.join(self.home, ".config"),
             "XDG_DATA_HOME": os.path.join(self.home, ".local", "share"),
             "XDG_STATE_HOME": os.path.join(self.home, ".state"),
             "TMPDIR": self.dir, "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
        e.update(extra)
        return e

    def run_script(self, script, *args, stdin=b"", **extra):
        p = subprocess.run([sys.executable, "-I", "-B", script, *args], input=stdin,
                           capture_output=True, timeout=60, env=self.env(**extra), cwd=self.work)
        return (p.returncode, p.stdout.decode("utf-8", "replace"),
                p.stderr.decode("utf-8", "replace"))
