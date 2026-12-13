"""Shared test helpers: hermetic environments and tool runners (no real home, no network)."""

import atexit
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOOLS = os.path.join(REPO, "tools", "library")
EXAMPLE = os.path.join(TOOLS, "example", "library")
FIXTURES = os.path.join(TOOLS, "tests", "fixtures")


_made = []


def mkd(prefix="lb-"):
    """A temp directory removed when the test process exits."""
    d = tempfile.mkdtemp(prefix=prefix)
    _made.append(d)
    return d


atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _made])


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def read_text(path):
    return read_bytes(path).decode("utf-8")


def make_env(**extra):
    env = {
        "HOME": mkd("lb-home-"),
        "XDG_CONFIG_HOME": mkd("lb-xdgc-"),
        "XDG_DATA_HOME": mkd("lb-xdg-"),
        "XDG_CACHE_HOME": mkd("lb-xdgk-"),
        "TMPDIR": mkd("lb-tmp-"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
    }
    env.update(extra)
    return env


def run(script, *args, env=None, cwd=None):
    """Run a tool script as `python3 -I -B`; return (rc, stdout, stderr)."""
    p = subprocess.run([sys.executable, "-I", "-B", script, *args], capture_output=True,
                       timeout=120, env=env or make_env(), cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def write_tree(files, root=None):
    """Create files {relpath: text} under a new (or given) directory and return it."""
    root = root or mkd("lb-tree-")
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    return root


def files_under(root):
    out = []
    for d, _, names in os.walk(root):
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), root))
    return sorted(out)
