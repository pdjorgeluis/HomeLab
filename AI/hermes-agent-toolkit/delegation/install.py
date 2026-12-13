#!/usr/bin/env python3
"""install.py - install the three delegation skills.

    python3 install.py --target hermes|claude-code|codex|opencode|generic
                       [--prefix DIR] [--dry-run] [--uninstall] [--yes]

Copies three skills (delegation-coordinator, delegation-lead, delegation-fit),
each into its own folder <skills>/<name>/SKILL.md of the target, under PREFIX
(default $XDG_DATA_HOME/delegation). It only adds skills: existing profiles,
souls, skills and boards are never changed. It prints what it would write or
wrote, and can uninstall only what it installed. Tested on Hermes only; other
targets follow the vendors' documented conventions and are untested.

If a skill's destination already exists and differs (a different skill, or a
copy you edited), the installer leaves that file alone, says so, installs the
incoming skill as ``<name>-alt`` and continues. A copy it installed itself and
you never edited is updated in place. The manifest records every file and the
name used for each skill, the -alt copy included, so `--uninstall --yes`
removes the -alt copy too. Plain `--uninstall` keeps a file you edited after
install and prints KEEP for it; `--uninstall --yes` removes it as well.

Stdlib only. Reads only this folder and the target. No network.
"""

import argparse
import hashlib
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.realpath(__file__))
MANIFEST = "manifest-delegation.json"
SKILLS = ("delegation-coordinator", "delegation-lead", "delegation-fit")
FALLBACK_SUFFIX = "-alt"

# Skills folder of each target; every skill goes to <folder>/<name>/SKILL.md.
TARGET_LAYOUT = {
    "hermes": ".hermes/skills",
    "claude-code": ".claude/skills",
    "codex": ".codex/delegation",
    "opencode": ".config/opencode/delegation",
    "generic": "delegation",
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
    return os.path.join(base, "delegation")


def source_rel(name):
    return os.path.join("tools", "delegation", "skills", name, "SKILL.md")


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
    out(f"delegation install: target={target} root={root}{' (dry run)' if dry_run else ''}")
    for name in SKILLS:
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
    if not dry_run:
        save_manifest(root, list(known.values()), dirs, used)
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
    out(f"delegation uninstall: root={root}{' (dry run)' if dry_run else ''}")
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
        description="Install the three delegation skills (they only add skills; nothing existing is changed).",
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
