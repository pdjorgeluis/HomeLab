#!/usr/bin/env python3
"""install.py - install the code-team skills (every tools/code-team/skills/<name>/SKILL.md found).

    python3 install.py --target hermes|claude-code|codex|opencode|generic
                       [--prefix DIR] [--dry-run] [--uninstall] [--yes]

The skills are discovered, not listed: each folder below tools/code-team/skills/ that holds a
SKILL.md is copied to <skills folder of the target>/<name>/SKILL.md under PREFIX (default
$XDG_DATA_HOME/code-team). Only skill files are written: no configuration, service, hook, profile
or credential is ever read or changed, and the templates and role charters are not installed
(you copy them yourself, see the documents). The plan or result is printed, and a manifest lets
the same installer remove exactly what it put there. Tested on Hermes only; other targets follow
the vendors' documented conventions and are untested.

When a destination exists and differs (another skill, or your edited copy), that file is left
alone and the incoming skill is installed as ``<name>-alt``; a copy this installer wrote and you
never edited is updated in place. The manifest names every file, the -alt copy included, so
`--uninstall --yes` removes it too. Plain `--uninstall` prints KEEP for a file edited since
install and leaves it; `--uninstall --yes` removes it as well.

Stdlib only. Reads only this folder and the target. No network.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time

REPO = os.path.dirname(os.path.realpath(__file__))
MANIFEST = "manifest-code-team.json"
SKILLS_DIR = os.path.join("tools", "code-team", "skills")
NAME_OK = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FALLBACK_SUFFIX = "-alt"

# Skills folder of each target; every skill goes to <folder>/<name>/SKILL.md.
TARGET_LAYOUT = {
    "hermes": ".hermes/skills",
    "claude-code": ".claude/skills",
    "codex": ".codex/code-team",
    "opencode": ".config/opencode/code-team",
    "generic": "code-team",
}


class InstallError(Exception):
    pass


def read_repo(rel):
    try:
        with open(os.path.join(REPO, rel), "rb") as f:
            return f.read()
    except OSError as exc:
        raise InstallError(f"missing source file {rel}: {exc.strerror}")


def default_prefix(env):
    base = env.get("XDG_DATA_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "code-team")


def source_rel(name):
    return os.path.join(SKILLS_DIR, name, "SKILL.md")


def discover():
    """Sorted names of the folders below tools/code-team/skills/ that hold a SKILL.md."""
    base = os.path.join(REPO, SKILLS_DIR)
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return []
    return [n for n in names if NAME_OK.match(n) and os.path.isfile(os.path.join(base, n, "SKILL.md"))]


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


def save_manifest(root, files, dirs, skills):
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, MANIFEST), "w", encoding="utf-8") as f:
        json.dump({"files": files, "dirs": sorted(set(dirs)), "skills": skills}, f, indent=2)


def _missing_dirs(path):
    out, d = [], os.path.dirname(path)
    while d and not os.path.isdir(d):
        out.append(d)
        nd = os.path.dirname(d)
        if nd == d:
            break
        d = nd
    return out


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def install(target, prefix, explicit_prefix, dry_run, yes, out=print):
    root = os.path.abspath(prefix)
    manifest = load_manifest(root)
    known = {e["path"]: e for e in manifest.get("files", [])}
    dirs = list(manifest.get("dirs", []))
    used = dict(manifest.get("skills", {}))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    planned = 0
    skills = discover()
    if not skills:
        print(f"install.py: no skills found under {SKILLS_DIR}; nothing to install", file=sys.stderr)
    out(f"code-team install: target={target} root={root}{' (dry run)' if dry_run else ''}")
    for name in skills:
        data = read_repo(source_rel(name))
        digest = hashlib.sha256(data).hexdigest()
        use = name
        dest = skill_dest(root, target, use, explicit_prefix)
        action = "WRITE    "
        if os.path.lexists(dest) and not os.path.isdir(dest) and _sha(dest) != digest:
            ours_untouched = dest in known and known[dest].get("sha256") == _sha(dest)
            if yes:
                action = "OVERWRITE"
            elif ours_untouched:
                action = "UPDATE   "
            else:
                out(f"COLLIDE   {dest} (exists and differs); left alone")
                use = name + FALLBACK_SUFFIX
                out(f"NAME COLLISION: '{name}' exists; the incoming skill goes to '{use}'")
                dest = skill_dest(root, target, use, explicit_prefix)
                action = "WRITE    "
                if os.path.lexists(dest) and not os.path.isdir(dest) and _sha(dest) != digest:
                    out(f"SKIP      {dest} (exists and differs; use --yes to overwrite)")
                    continue
        out(f"SKILL     {use} -> {dest}")
        if os.path.lexists(dest) and not os.path.isdir(dest) and _sha(dest) == digest:
            out(f"UNCHANGED {dest}")
            known[dest] = {"path": dest, "sha256": digest, "name": use}
            used[name] = use
            planned += 1
            continue
        if action == "OVERWRITE":
            out(f"OVERWRITE {dest} (backup {dest}.bak-{stamp})")
        else:
            out(f"{action} {dest}")
        planned += 1
        used[name] = use
        if dry_run:
            continue
        for d in reversed(_missing_dirs(dest)):
            os.makedirs(d, exist_ok=True)
            dirs.append(d)
        if action == "OVERWRITE":
            os.replace(dest, f"{dest}.bak-{stamp}")
        with open(dest, "wb") as f:
            f.write(data)
        known[dest] = {"path": dest, "sha256": digest, "name": use}
    if not dry_run and skills:
        save_manifest(root, list(known.values()), dirs, used)
    out(f"manifest: {len(known) if not dry_run else planned} file(s) "
        f"{'planned' if dry_run else 'recorded'} under {root}")
    for name in skills:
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
    out(f"code-team uninstall: root={root}{' (dry run)' if dry_run else ''}")
    kept = []
    for entry in manifest.get("files", []):
        dest = entry["path"]
        if not os.path.lexists(dest):
            out(f"MISSING   {dest}")
            continue
        if _sha(dest) != entry.get("sha256") and not yes:
            out(f"KEEP      {dest} (modified since install; use --yes to remove)")
            kept.append(entry)
            continue
        out(f"REMOVE    {dest}")
        if not dry_run:
            os.remove(dest)
    if not dry_run:
        if kept:
            # Keep the manifest for what is left, so a later --uninstall --yes can finish.
            skills = {k: v for k, v in manifest.get("skills", {}).items()
                      if any(e.get("name") == v for e in kept)}
            save_manifest(root, kept, manifest.get("dirs", []), skills)
        else:
            try:
                os.remove(path)
            except OSError:
                pass
        if not kept:
            for d in sorted(set(manifest.get("dirs", [])), key=len, reverse=True):
                try:
                    os.rmdir(d)
                except OSError:
                    pass
    return 0


def build_parser():
    p = argparse.ArgumentParser(
        prog="install.py",
        description="Install the code-team skills (they only add skills; nothing existing is changed).",
        epilog=("An incoming skill whose name is taken by a different file goes to <name>-alt; the "
                "-alt copy is in the manifest, so `--uninstall --yes` removes it too. Plain "
                "`--uninstall` keeps files you edited after install (KEEP)."))
    p.add_argument("--target", choices=sorted(TARGET_LAYOUT), default="generic")
    p.add_argument("--prefix", metavar="DIR", help="install under DIR instead of the real home directory")
    p.add_argument("--dry-run", action="store_true", help="print the plan; write nothing")
    p.add_argument("--uninstall", action="store_true", help="remove what this installer installed")
    p.add_argument("--yes", action="store_true", help="overwrite or remove edited files too")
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
