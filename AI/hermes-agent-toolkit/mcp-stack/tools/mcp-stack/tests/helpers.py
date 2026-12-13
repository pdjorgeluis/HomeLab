"""Shared test helpers: hermetic environments, a stub `hermes`, tool runners (no real home, no network)."""

import atexit
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOOLS = os.path.join(REPO, "tools", "mcp-stack")
FIXTURES = os.path.join(TOOLS, "tests", "fixtures")
FAKE_HERMES = os.path.join(FIXTURES, "fake-hermes")
FAKE_DIR = os.path.join(FIXTURES, "fake-hermes.d")
MATRIX = os.path.join(TOOLS, "mcpmatrix.py")
SIZE = os.path.join(TOOLS, "mcpsize.py")

_made = []


def mkd(prefix="ms-"):
    """A temp directory removed when the test process exits."""
    d = tempfile.mkdtemp(prefix=prefix)
    _made.append(d)
    return d


atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _made])


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def make_env(**extra):
    env = {
        "HOME": mkd("ms-home-"),
        "XDG_CONFIG_HOME": mkd("ms-xdgc-"),
        "XDG_DATA_HOME": mkd("ms-xdg-"),
        "TMPDIR": mkd("ms-tmp-"),
        "PATH": "/usr/bin:/bin",
        "LANG": "C.UTF-8",
    }
    env.update(extra)
    return env


def run(script, *args, env=None, cwd=None):
    """Run a tool script as `python3 -I -B`; return (rc, stdout, stderr)."""
    p = subprocess.run([sys.executable, "-I", "-B", script, *args], capture_output=True,
                       timeout=120, env=env if env is not None else make_env(), cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def fake_dir(**files):
    """Copy the invented stub data to a new directory and override or add files {name: text}
    (in a name `__` is a dot and `_` a hyphen: alpha__test__docs_server__txt is alpha.test.docs-server.txt).
    """
    d = os.path.join(mkd("ms-fake-"), "d")
    shutil.copytree(FAKE_DIR, d)
    for name, text in files.items():
        with open(os.path.join(d, name.replace("__", "\0").replace("_", "-").replace("\0", ".")), "w", encoding="utf-8") as f:
            f.write(text)
    return d
