#!/usr/bin/env python3
"""install.py - install change-protocol (checker, templates, example, skill).

    python3 install.py [--target hermes|claude-code|codex|opencode|generic]
                       [--prefix DIR] [--dry-run] [--uninstall] [--yes]

Copies the checker, the two templates, the worked example (when the source
tree has one) and the licence into PREFIX (default
$XDG_DATA_HOME/change-protocol), writes the skill or instruction file for the
target, and prints a manifest of what it wrote. An existing file that differs
is never overwritten without --yes; with --yes it is first backed up as
<file>.bak-<timestamp>. --uninstall removes only files named in the manifest
(PREFIX/.cp-manifest.json).

Tested on Hermes only; other targets follow the vendors' documented
conventions and are untested. Windows is not supported.
"""

import argparse
import hashlib
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.realpath(__file__))
MANIFEST = ".cp-manifest.json"
TARGETS = ("hermes", "claude-code", "codex", "opencode", "generic")
TOOL_DIR = "tools/changeprotocol"
TOOL_FILES = ("chgcheck.py", "templates/changelog-entry.md", "templates/rollback-runbook.md")
EXAMPLE_DIR = TOOL_DIR + "/example"

# Where each target's file goes, relative to the target root (the prefix when
# --prefix is given, else the home directory). kind: skill = SKILL.md in a
# folder named change-protocol; snippet = an AGENTS.md-style snippet the user
# includes by hand (existing instruction files are never edited). Locations are
# vendors' conventions as we understand them: UNVERIFIED until docs/TARGETS.md
# says so.
TARGET_LAYOUT = {
    "hermes": ("skill", ".hermes/skills/change-protocol/SKILL.md"),
    "claude-code": ("skill", ".claude/skills/change-protocol/SKILL.md"),
    "codex": ("snippet", ".codex/change-protocol.md"),
    "opencode": ("snippet", ".config/opencode/change-protocol.md"),
    "generic": ("snippet", "change-protocol-AGENTS.md"),
}

SNIPPET = """# change-protocol (a method for changing an agent setup)

Tested on Hermes only; other targets follow the vendors' documented
conventions and are untested.

- One change, one git commit; one dated changelog entry in the same commit;
  one rollback runbook for anything that touches a system.
- Check a record's shape (never whether a command is real):
  `python3 -I -B {root}/tools/changeprotocol/chgcheck.py --kind entry|runbook|changelog PATH`
- Templates: `{root}/tools/changeprotocol/templates/`.
"""


class InstallError(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_repo(rel):
    path = os.path.join(REPO, *rel.split("/"))
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as exc:
        raise InstallError(f"missing source file {rel}: {exc.strerror}")


def default_prefix(env):
    base = env.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "change-protocol")


def example_files():
    """Repo-relative paths of the worked example, if the source tree has one."""
    top = os.path.join(REPO, *EXAMPLE_DIR.split("/"))
    out = []
    for d, dirs, names in os.walk(top):
        dirs[:] = sorted(x for x in dirs if x != "__pycache__")
        for n in sorted(names):
            if ".bak" in n or n.endswith(".pyc"):
                continue
            out.append(os.path.relpath(os.path.join(d, n), REPO).replace(os.sep, "/"))
    return out


def plan_files(target, prefix, explicit_prefix):
    """Return the ordered [(dest_path, bytes)] to write."""
    root = os.path.abspath(prefix)
    rels = ["LICENSE"]
    if os.path.exists(os.path.join(REPO, "NOTICE.md")):
        rels.append("NOTICE.md")
    rels += [f"{TOOL_DIR}/{name}" for name in TOOL_FILES]
    rels += example_files()
    files = [(os.path.join(root, *rel.split("/")), read_repo(rel)) for rel in rels]
    kind, rel = TARGET_LAYOUT[target]
    troot = root if explicit_prefix else os.path.expanduser("~")
    if kind == "skill":
        text = read_repo(f"{TOOL_DIR}/SKILL.md").decode("utf-8", "replace")
        data = text.replace("{{CP_ROOT}}", root).encode("utf-8")
    else:
        data = SNIPPET.format(root=root).encode("utf-8")
    files.append((os.path.join(troot, *rel.split("/")), data))
    return files


def load_manifest(root):
    path = os.path.join(root, MANIFEST)
    if not os.path.exists(path):
        return {"files": [], "dirs": []}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data.get("files"), list) and isinstance(data.get("dirs"), list):
            return data
    except (OSError, ValueError, AttributeError):
        pass
    raise InstallError(f"unreadable manifest {path}; refusing to touch anything")


def _missing_dirs(path, stop):
    """Directories that do not exist yet between ``stop`` and path's parent."""
    out, d = [], os.path.dirname(path)
    while d and not os.path.isdir(d):
        out.append(d)
        nd = os.path.dirname(d)
        if nd == d:
            break
        d = nd
    return out


def install(target, prefix, explicit_prefix, dry_run, yes, out=print):
    root = os.path.abspath(prefix)
    manifest = load_manifest(root)
    known = {e["path"]: e for e in manifest["files"]}
    dirs = list(manifest["dirs"])
    stamp = time.strftime("%Y%m%d-%H%M%S")
    skipped = planned = 0
    out(f"change-protocol install: target={target} "
        f"root={root}{' (dry run)' if dry_run else ''}")
    for dest, data in plan_files(target, prefix, explicit_prefix):
        digest = sha256(data)
        exists = os.path.lexists(dest)
        if exists and os.path.isdir(dest):
            raise InstallError(f"{dest} is a directory")
        if exists:
            with open(dest, "rb") as f:
                same = sha256(f.read()) == digest
            if same:
                out(f"UNCHANGED {dest}")
                planned += 1
                known.setdefault(dest, {"path": dest, "sha256": digest})
                continue
            if not yes:
                out(f"SKIP      {dest} (exists and differs; use --yes to overwrite with a backup)")
                skipped += 1
                continue
            action = f"OVERWRITE {dest} (backup {dest}.bak-{stamp})"
        else:
            action = f"WRITE     {dest}"
        out(action)
        planned += 1
        if dry_run:
            continue
        for d in reversed(_missing_dirs(dest, root)):
            os.makedirs(d, exist_ok=True)
            dirs.append(d)
        if exists:
            os.replace(dest, f"{dest}.bak-{stamp}")
        with open(dest, "wb") as f:
            f.write(data)
        if dest.endswith(".py"):
            os.chmod(dest, 0o755)
        known[dest] = {"path": dest, "sha256": digest}
    if not dry_run:
        for d in _missing_dirs(os.path.join(root, MANIFEST), root):
            os.makedirs(d, exist_ok=True)
            dirs.append(d)
        os.makedirs(root, exist_ok=True)
        with open(os.path.join(root, MANIFEST), "w", encoding="utf-8") as f:
            json.dump({"files": list(known.values()),
                       "dirs": sorted(set(dirs))}, f, indent=2)
    out(f"manifest: {len(known) if not dry_run else planned} file(s) "
        f"{'planned' if dry_run else 'recorded'} under {root}")
    return 1 if skipped else 0


def uninstall(prefix, dry_run, yes, out=print):
    root = os.path.abspath(prefix)
    path = os.path.join(root, MANIFEST)
    if not os.path.exists(path):
        out(f"nothing to uninstall: no manifest at {path}")
        return 0
    manifest = load_manifest(root)
    out(f"change-protocol uninstall: root={root}{' (dry run)' if dry_run else ''}")
    kept = 0
    for entry in manifest["files"]:
        dest = entry["path"]
        if not os.path.lexists(dest):
            out(f"MISSING   {dest}")
            continue
        with open(dest, "rb") as f:
            changed = sha256(f.read()) != entry.get("sha256")
        if changed and not yes:
            out(f"KEEP      {dest} (modified since install; use --yes to remove)")
            kept += 1
            continue
        out(f"REMOVE    {dest}")
        if not dry_run:
            os.remove(dest)
    if dry_run:
        return 0
    if kept:
        out("manifest kept: some files remain")
        return 1
    os.remove(path)
    for d in sorted(set(manifest["dirs"]), key=len, reverse=True):
        cache = os.path.join(d, "__pycache__")
        if os.path.isdir(cache) and not os.path.islink(cache):
            # Bytecode written by running the installed tools; safe to drop.
            for name in os.listdir(cache):
                if name.endswith(".pyc"):
                    os.remove(os.path.join(cache, name))
            try:
                os.rmdir(cache)
            except OSError:
                pass
        try:
            os.rmdir(d)
        except OSError:
            pass
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="install.py",
                                description="Install change-protocol (checker, templates, skill).")
    p.add_argument("--target", choices=TARGETS, default="generic")
    p.add_argument("--prefix", metavar="DIR")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--uninstall", action="store_true")
    p.add_argument("--yes", action="store_true")
    return p


def main(argv=None):
    if os.name == "nt":
        print("install.py: Windows is not supported", file=sys.stderr)
        return 2
    args = build_parser().parse_args(argv)
    prefix = os.path.expanduser(args.prefix) if args.prefix else default_prefix(os.environ)
    try:
        if args.uninstall:
            return uninstall(prefix, args.dry_run, args.yes)
        return install(args.target, prefix, bool(args.prefix), args.dry_run, args.yes)
    except InstallError as exc:
        print(f"install.py: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"install.py: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
