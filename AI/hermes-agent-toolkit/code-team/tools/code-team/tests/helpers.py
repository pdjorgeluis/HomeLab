"""Shared test helpers: run the checker as `python3 -I -B`, read fixtures, make scratch files (no network, no real home)."""

import atexit
import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOOLS = os.path.join(REPO, "tools", "code-team")
CODECHECK = os.path.join(TOOLS, "codecheck.py")
FIXTURES = os.path.join(TOOLS, "tests", "fixtures")
GOOD = os.path.join(FIXTURES, "good")
BAD = os.path.join(FIXTURES, "bad")
BAD_PAIRS = os.path.join(FIXTURES, "bad-pairs")

_made = []


def mkd(prefix="ct-"):
    """A temp directory removed when the test process exits."""
    d = tempfile.mkdtemp(prefix=prefix)
    _made.append(d)
    return d


atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _made])


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def env():
    return {"HOME": mkd("ct-home-"), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "TMPDIR": mkd("ct-tmp-")}


def check(*args, cwd=None):
    """Run codecheck.py; return (rc, stdout, stderr)."""
    p = subprocess.run([sys.executable, "-I", "-B", CODECHECK, *args], capture_output=True,
                       timeout=60, env=env(), cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def rules(out):
    """The set of rule ids printed on FAIL lines."""
    return set(re.findall(r"^FAIL [^\n]*?: ([A-Z]\d+): ", out, re.M))


def mutated(good_name, old, new, name=None, count=1):
    """Write a copy of a good fixture with `old` replaced by `new` into a scratch dir; return its path.
    The copy keeps the good fixture's file name unless `name` is given."""
    text = read(os.path.join(GOOD, good_name))
    assert old in text, (good_name, old)
    return write(os.path.join(mkd("ct-mut-"), name or good_name), text.replace(old, new, count))
