#!/usr/bin/env python3
"""install.py - install the three request-budget skills.

    python3 install.py --target hermes|claude-code|codex|opencode|generic
                       [--prefix DIR] [--dry-run] [--uninstall] [--yes]

Copies three skills (request-budget, request-budget-claude,
request-budget-capped-tier), each into its own folder <skills>/<name>/SKILL.md
of the target, under PREFIX (default $XDG_DATA_HOME/request-budget), prints a
manifest of what it would write or wrote, and can uninstall only what it
installed. Tested on Hermes only; other targets follow the vendors' documented
conventions and are untested.

If a skill's destination already exists and differs, the installer prints
the documented fallback name ``<name>-alt``, installs that skill under it and
continues; the manifest records the name used for each skill.

Stdlib only. Reads only the repo and the target. No network.
"""

import argparse
import hashlib
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.realpath(__file__))
MANIFEST = ".rb-manifest.json"
SKILLS = ("request-budget", "request-budget-claude", "request-budget-capped-tier")
FALLBACK_SUFFIX = "-alt"

# Skills folder of each target; every skill goes to <folder>/<name>/SKILL.md.
TARGET_LAYOUT = {
    "hermes": ".hermes/skills",
    "claude-code": ".claude/skills",
    "codex": ".codex/request-budget",
    "opencode": ".config/opencode/request-budget",
    "generic": "request-budget",
}


class InstallError(Exception):
    pass


def read_repo(rel):
    path = os.path.join(REPO, rel)
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as exc:
        raise InstallError(f"missing source file {rel}: {exc.strerror}")


def default_prefix(env):
    base = env.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "request-budget")


def source_rel(name):
    return os.path.join("tools", "request-budget", "skills", name, "SKILL.md")


def skill_dest(root, target, name, explicit_prefix):
    troot = root if explicit_prefix else os.path.expanduser("~")
    return os.path.join(troot, TARGET_LAYOUT[target], name, "SKILL.md")


def load_manifest(root):
    path = os.path.join(root, MANIFEST)
    if not os.path.exists(path):
        return {"files": [], "dirs": [], "skills": {}}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data.get("files"), list):
            return data
    except (OSError, ValueError, AttributeError):
        pass
    raise InstallError(f"unreadable manifest {path}; refusing to touch anything")


def _missing_dirs(path, stop):
    out, d = [], os.path.dirname(path)
    while d and not os.path.isdir(d):
        out.append(d)
        nd = os.path.dirname(d)
        if nd == d:
            break
        d = nd
    return out


def _differs(dest, digest):
    with open(dest, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest() != digest


def install(target, prefix, explicit_prefix, dry_run, yes, out=print):
    root = os.path.abspath(prefix)
    manifest = load_manifest(root)
    known = {e["path"]: e for e in manifest.get("files", [])}
    dirs = list(manifest.get("dirs", []))
    used = dict(manifest.get("skills", {}))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    planned = 0
    out(f"request-budget install: target={target} root={root}"
        f"{' (dry run)' if dry_run else ''}")
    for name in SKILLS:
        data = read_repo(source_rel(name))
        digest = hashlib.sha256(data).hexdigest()
        use = name
        dest = skill_dest(root, target, use, explicit_prefix)
        if os.path.lexists(dest) and not os.path.isdir(dest) and _differs(dest, digest) \
                and not yes and dest not in known:
            out(f"COLLIDE   {dest} (exists and differs; use --yes to overwrite)")
            use = name + FALLBACK_SUFFIX
            out(f"NAME COLLISION: '{name}' exists; using fallback '{use}'")
            dest = skill_dest(root, target, use, explicit_prefix)
        out(f"SKILL     {use} -> {dest}")
        if os.path.lexists(dest) and not os.path.isdir(dest):
            if not _differs(dest, digest):
                out(f"UNCHANGED {dest}")
                known[dest] = {"path": dest, "sha256": digest, "name": use}
                used[name] = use
                planned += 1
                continue
            if not yes:
                out(f"SKIP      {dest} (exists and differs; use --yes to overwrite)")
                continue
            out(f"OVERWRITE {dest} (backup {dest}.bak-{stamp})")
        else:
            out(f"WRITE     {dest}")
        planned += 1
        used[name] = use
        if dry_run:
            continue
        for d in reversed(_missing_dirs(dest, root)):
            os.makedirs(d, exist_ok=True)
            dirs.append(d)
        if os.path.lexists(dest):
            os.replace(dest, f"{dest}.bak-{stamp}")
        with open(dest, "wb") as f:
            f.write(data)
        known[dest] = {"path": dest, "sha256": digest, "name": use}
    if not dry_run:
        os.makedirs(root, exist_ok=True)
        with open(os.path.join(root, MANIFEST), "w", encoding="utf-8") as f:
            json.dump({"files": list(known.values()),
                       "dirs": sorted(set(dirs)),
                       "skills": used}, f, indent=2)
    out(f"manifest: {len(known) if not dry_run else planned} file(s) "
        f"{'planned' if dry_run else 'recorded'} under {root}")
    for name in SKILLS:
        if name in used:
            out(f"  skill {name} -> {used[name]}")
    return 0


def uninstall(prefix, dry_run, yes, out=print):
    root = os.path.abspath(prefix)
    path = os.path.join(root, MANIFEST)
    if not os.path.exists(path):
        out(f"nothing to uninstall: no manifest at {path}")
        return 0
    manifest = load_manifest(root)
    out(f"request-budget uninstall: root={root}{' (dry run)' if dry_run else ''}")
    for entry in manifest.get("files", []):
        dest = entry["path"]
        if not os.path.lexists(dest):
            out(f"MISSING   {dest}")
            continue
        with open(dest, "rb") as f:
            changed = hashlib.sha256(f.read()).hexdigest() != entry.get("sha256")
        if changed and not yes:
            out(f"KEEP      {dest} (modified since install; use --yes to remove)")
            continue
        out(f"REMOVE    {dest}")
        if not dry_run:
            os.remove(dest)
    if not dry_run:
        try:
            os.remove(path)
        except OSError:
            pass
        for d in sorted(set(manifest.get("dirs", [])), key=len, reverse=True):
            try:
                os.rmdir(d)
            except OSError:
                pass
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="install.py",
                                description="Install the three request-budget skills.")
    p.add_argument("--target", choices=sorted(TARGET_LAYOUT), default="generic")
    p.add_argument("--prefix", metavar="DIR")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--uninstall", action="store_true")
    p.add_argument("--yes", action="store_true")
    return p


def main(argv=None):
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
