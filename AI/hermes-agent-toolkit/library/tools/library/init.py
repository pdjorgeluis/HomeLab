#!/usr/bin/env python3
"""init.py - scaffold a new, empty library from the templates.

    python3 -I -B init.py DIR [--force]

Creates DIR (and parents) with SCHEMA.md, README.md, index.md, log.md, the
folders entities/ concepts/ comparisons/ queries/ raw/ _meta/audit/ and
_meta/tangent-ledger.md, taken from the `templates/` folder beside this script.
Runs `git init` in DIR when git is installed and DIR is not already inside a
repository (it says which it did). Prints the created tree. A fresh scaffold
passes lint.py with RESULT: OK.

A non-empty DIR is refused (exit 2). With --force the scaffold goes in anyway,
but a file that already exists is never overwritten ("kept").

Exit codes: 0 done, 2 refused or usage error, 1 unexpected. Stdlib only.
"""

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, "templates")

# template file -> path inside the new library (a changeable default)
FILES = {
    "SCHEMA.md": "SCHEMA.md",
    "README.md": "README.md",
    "index.md": "index.md",
    "log.md": "log.md",
    "tangent-ledger.md": os.path.join("_meta", "tangent-ledger.md"),
}
# Empty folders; a .gitkeep keeps each in git.
FOLDERS = ("entities", "concepts", "comparisons", "queries", "raw", os.path.join("_meta", "audit"))


class Refused(Exception):
    pass


def git_status(target):
    """Run `git init` in target when sensible; return one line saying what happened."""
    if shutil.which("git") is None:
        return "git: not installed; no repository created"
    probe = subprocess.run(["git", "-C", target, "rev-parse", "--is-inside-work-tree"],
                           capture_output=True, text=True)
    if probe.returncode == 0 and probe.stdout.strip() == "true":
        return "git: not run; the directory is already inside a repository"
    done = subprocess.run(["git", "init", "-q", target], capture_output=True, text=True)
    if done.returncode != 0:
        return f"git: `git init` failed ({done.stderr.strip()[:80]}); no repository created"
    return "git: ran `git init` (no commit made)"


def print_tree(root, prefix=""):
    """Print the folder tree below root (the .git folder is left out)."""
    if not prefix:
        print(f"{root}/")
    entries = sorted(e for e in os.listdir(root) if e != ".git")
    for i, name in enumerate(entries):
        last = i == len(entries) - 1
        full = os.path.join(root, name)
        print(f"{prefix}{'`-- ' if last else '|-- '}{name}{'/' if os.path.isdir(full) else ''}")
        if os.path.isdir(full):
            print_tree(full, prefix + ("    " if last else "|   "))


def scaffold(target, force):
    exists = os.path.exists(target)
    if exists and not os.path.isdir(target):
        raise Refused(f"not a directory: {target}")
    if exists and os.listdir(target) and not force:
        raise Refused(f"{target} is not empty; pick a new directory or pass --force "
                      "(existing files are never overwritten)")
    today = dt.date.today().isoformat()
    os.makedirs(target, exist_ok=True)
    kept = []
    for src, rel in FILES.items():
        dest = os.path.join(target, rel)
        if os.path.exists(dest):
            kept.append(rel)
            continue
        try:
            with open(os.path.join(TEMPLATES, src), encoding="utf-8") as f:
                text = f.read().replace("{{DATE}}", today)
        except OSError as exc:
            raise Refused(f"missing template {src}: {exc.strerror}")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(text)
    for d in FOLDERS:
        os.makedirs(os.path.join(target, d), exist_ok=True)
        keep = os.path.join(target, d, ".gitkeep")
        if not os.listdir(os.path.join(target, d)):
            open(keep, "w").close()
    return kept


def main(argv=None):
    p = argparse.ArgumentParser(prog="init.py", description="Scaffold a new, empty library.")
    p.add_argument("dir", metavar="DIR", help="where the new library goes")
    p.add_argument("--force", action="store_true",
                   help="scaffold into a non-empty DIR; existing files are kept, never overwritten")
    args = p.parse_args(argv)
    target = os.path.abspath(os.path.expanduser(args.dir))
    try:
        kept = scaffold(target, args.force)
    except Refused as exc:
        print(f"init.py: {exc}", file=sys.stderr)
        return 2
    print(git_status(target))
    for rel in kept:
        print(f"exists, kept: {rel}")
    print("created:")
    print_tree(target)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
