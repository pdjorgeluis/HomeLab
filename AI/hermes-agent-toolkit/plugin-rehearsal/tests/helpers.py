"""Shared helpers: scratch trees built from nothing, hermetic environments, script runners."""

import atexit
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_made = []


def mkd(prefix="pr-"):
    d = tempfile.mkdtemp(prefix=prefix)
    _made.append(d)
    return d


atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _made])


def make_env(**extra):
    env = {"HOME": mkd("pr-home-"), "TMPDIR": mkd("pr-tmp-"), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    env.update(extra)
    return env


def run(script, *args, env=None, cwd=None):
    p = subprocess.run([sys.executable, "-I", "-B", script, *args], capture_output=True, timeout=120,
                       env=env if env is not None else make_env(), cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def tree(files, root=None):
    """Write {relative name: text} under a new scratch directory (or `root`); return the directory."""
    root = root or mkd("pr-tree-")
    for name, text in files.items():
        p = os.path.join(root, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
    return root
