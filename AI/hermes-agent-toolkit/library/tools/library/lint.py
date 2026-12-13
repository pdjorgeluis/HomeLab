#!/usr/bin/env python3
"""lint.py - check a library's pages and raw layer against its own SCHEMA.md.

    python3 -I -B lint.py [--root DIR] [--fix]

The library root has no default: pass `--root DIR` or set `LIBRARY_ROOT`
(neither: exit 2). Output has this shape:

    AUTO-FIXED: <n> (<what> xN, ...)       or  AUTO-FIXED: 0
    WOULD FIX:                             only when something fixable was found
      <check>: <path> (<detail>)           and --fix was not given
    REPORT ONLY:
      <check>: <path> (<detail>)           or  REPORT ONLY: none
    RESULT: OK                             exit 0
    RESULT: FAIL - <n> report-only item(s)  exit 1

Fixable defects (a page missing `created` or `updated`, a page missing from
index.md, a log line with the word `clarify`) are changed ONLY with --fix; without
it they are listed under WOULD FIX and count toward FAIL. Everything else is
reported and never changed: orphan, broken-link, contradiction, staleness, tag,
page-size, sha256-drift, log-rotation.

The tag taxonomy is read from the library's own SCHEMA.md: every backtick-quoted
token inside the section whose heading contains "Tag taxonomy" (any case). A
missing SCHEMA.md or section is a usage error (exit 2).

Exit codes: 0 OK, 1 findings, 2 usage error or unreadable root. Stdlib only.
"""

import argparse
import hashlib
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ENV_ROOT = "LIBRARY_ROOT"

# Changeable defaults (a library may need other numbers):
STALE_DAYS = 90            # staleness: page older than this AND older than its newest source by more than this
MAX_PAGE_LINES = 200       # page-size
MAX_LOG_ENTRIES = 500      # log-rotation
SCAN_DIRS = ("entities", "concepts", "comparisons", "queries")   # the living, typed pages
META_DIR = "_meta"         # frontmatter-checked only; their links count as inbound
INDEX_SECTIONS = {"entities": "## Entities", "concepts": "## Concepts",
                  "comparisons": "## Comparisons", "queries": "## Queries"}
KEY_ORDER_AFTER = "title"  # a missing created/updated is inserted after this key (else at the top)

TODAY = date.today()
WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")
LOG_ENTRY = re.compile(r"^## \[\d{4}-\d{2}-\d{2}\] ")


class UsageError(Exception):
    pass


def read(path):
    return Path(path).read_text(encoding="utf-8")


def fence_close(lines):
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return i
    return None


def split_frontmatter(text):
    """(fields, has_frontmatter); fields are raw key -> raw value strings."""
    lines = text.split("\n")
    close = fence_close(lines)
    if close is None:
        return {}, False
    fm = {}
    for line in lines[1:close]:
        line = line.strip()
        if line and not line.startswith("#") and ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    return fm, True


def parse_list(val):
    val = (val or "").strip()
    if val.startswith("[") and val.endswith("]"):
        val = val[1:-1]
    return [x.strip().strip("\"'") for x in val.split(",") if x.strip().strip("\"'")]


def link_target(raw):
    """[[slug|alias]], [[slug#part]], [[dir/slug]] and [[slug.md]] all mean slug."""
    t = raw.split("|", 1)[0].split("#", 1)[0].strip()
    t = t.rsplit("/", 1)[-1]
    return t[:-3] if t.endswith(".md") else t


def split_body_bytes(data):
    """The bytes the raw layer hashes: after the closing fence, leading blank lines stripped."""
    lines = data.split(b"\n")
    if lines and lines[0].rstrip(b"\r") == b"---":
        for i in range(1, len(lines)):
            if lines[i].rstrip(b"\r") == b"---":
                body = lines[i + 1:]
                while body and body[0].strip() == b"":
                    body.pop(0)
                return b"\n".join(body)
    return data


class Library:
    def __init__(self, root):
        self.root = Path(root)
        if not self.root.is_dir():
            raise UsageError(f"library root is not a readable directory: {root}")
        self.taxonomy = self.read_taxonomy()
        self.pages = {}
        for d in SCAN_DIRS + (META_DIR,):
            layer = self.root / d
            if not layer.is_dir():
                continue
            files = sorted(layer.rglob("*.md")) if d == META_DIR else sorted(layer.glob("*.md"))
            for f in files:
                text = read(f)
                fm, has = split_frontmatter(text)
                self.pages[f.stem] = {
                    "path": f, "rel": f.relative_to(self.root).as_posix(), "dir": d, "text": text,
                    "fm": fm, "has_fm": has, "links": [link_target(x) for x in WIKILINK.findall(text)],
                    "raw_links": WIKILINK.findall(text), "lines": len(text.splitlines()),
                }
        self.raw_files = sorted((self.root / "raw").rglob("*.md")) if (self.root / "raw").is_dir() else []
        self.resolvable = set(self.pages) | {f.stem for f in self.raw_files}

    def read_taxonomy(self):
        schema = self.root / "SCHEMA.md"
        if not schema.is_file():
            raise UsageError(f"no SCHEMA.md in {self.root}; the tag taxonomy is read from it")
        lines = read(schema).split("\n")
        start = level = None
        for i, line in enumerate(lines):
            m = re.match(r"^(#{1,6})\s+(.*)$", line)
            if m and "tag taxonomy" in m.group(2).lower():
                start, level = i, len(m.group(1))
                break
        if start is None:
            raise UsageError("SCHEMA.md has no section whose heading contains 'Tag taxonomy'")
        section = []
        for line in lines[start + 1:]:
            m = re.match(r"^(#{1,6})\s", line)
            if m and len(m.group(1)) <= level:
                break
            section.append(line)
        return set(re.findall(r"`([^`\n]+)`", "\n".join(section)))

    def index_text(self):
        p = self.root / "index.md"
        return read(p) if p.is_file() else ""

    def log_entries(self):
        p = self.root / "log.md"
        if not p.is_file():
            return []
        return [(i, l) for i, l in enumerate(read(p).split("\n"), 1) if LOG_ENTRY.match(l)]


# ------------------------------------------------------------------ fixable defects

def plan_frontmatter(lib):
    items = []
    for slug in sorted(lib.pages):
        pg = lib.pages[slug]
        if not pg["has_fm"]:
            continue
        for field in ("created", "updated"):
            if field not in pg["fm"]:
                items.append(("frontmatter", pg["rel"], f"missing {field}; would add {field}: {TODAY}", (slug, field)))
    return items


def apply_frontmatter(lib, items):
    for slug in sorted({i[3][0] for i in items}):
        pg = lib.pages[slug]
        lines = pg["text"].split("\n")
        close = fence_close(lines)
        add = [f"{f}: {TODAY}" for s, f in (i[3] for i in items) if s == slug]
        at = 1
        for i in range(1, close):
            if lines[i].startswith(KEY_ORDER_AFTER + ":"):
                at = i + 1
                break
        lines[at:at] = add
        pg["path"].write_text("\n".join(lines), encoding="utf-8")


def plan_index(lib):
    indexed = {link_target(x) for x in WIKILINK.findall(lib.index_text())}
    return [("index-entry", pg["rel"], f"not listed in index.md; would add under {INDEX_SECTIONS[pg['dir']]}", slug)
            for slug, pg in sorted(lib.pages.items()) if pg["dir"] in INDEX_SECTIONS and slug not in indexed]


def apply_index(lib, items):
    path = lib.root / "index.md"
    lines = (read(path) if path.is_file() else "# Index\n").split("\n")
    for _, _, _, slug in items:
        pg = lib.pages[slug]
        header = INDEX_SECTIONS[pg["dir"]]
        title = pg["fm"].get("title", "").strip("\"'") or slug
        entry = f"- [[{slug}]] - {title}"
        if header not in lines:
            while lines and lines[-1] == "":
                lines.pop()
            lines += ["", header, entry, ""]
            continue
        i = lines.index(header) + 1
        while i < len(lines) and not lines[i].startswith("## "):
            i += 1
        j = i
        while j > 0 and lines[j - 1].strip() == "":
            j -= 1
        lines.insert(j, entry)
    path.write_text("\n".join(lines), encoding="utf-8")


def plan_log(lib):
    items = []
    for lineno, line in lib.log_entries():
        m = re.match(r"^## \[(\d{4}-\d{2}-\d{2})\] clarify \| (.+)$", line)
        if m:
            items.append(("log-shape", f"log.md", f"line {lineno}: action 'clarify' should be 'query'", lineno))
    return items


def apply_log(lib, items):
    path = lib.root / "log.md"
    lines = read(path).split("\n")
    for _, _, _, lineno in items:
        lines[lineno - 1] = lines[lineno - 1].replace("] clarify |", "] query |", 1)
    path.write_text("\n".join(lines), encoding="utf-8")


# ------------------------------------------------------------------ report-only checks

def check_orphan(lib):
    inbound = {s: set() for s in lib.pages}
    for src, pg in lib.pages.items():
        for t in pg["links"]:
            if t in inbound and t != src:
                inbound[t].add(src)
    return [("orphan", pg["rel"], "no inbound links") for s, pg in sorted(lib.pages.items())
            if pg["dir"] in SCAN_DIRS and not inbound[s]]


def check_broken_link(lib):
    out = []
    for s, pg in sorted(lib.pages.items()):
        if pg["dir"] not in SCAN_DIRS:
            continue
        for raw, target in zip(pg["raw_links"], pg["links"]):
            if target not in lib.resolvable:
                out.append(("broken-link", pg["rel"], f"[[{raw}]] does not resolve"))
    return out


def check_contradiction(lib):
    out = []
    for s, pg in sorted(lib.pages.items()):
        if pg["dir"] not in SCAN_DIRS:
            continue
        fm = pg["fm"]
        listed = parse_list(fm.get("contradictions", ""))
        if fm.get("contested", "").lower() == "true" and not listed:
            out.append(("contradiction", pg["rel"], "contested: true but no contradictions: list"))
        for t in listed:
            if link_target(t) not in lib.pages:
                out.append(("contradiction", pg["rel"], f"contradictions: target '{t}' does not exist"))
    return out


def source_date(ref):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", ref.rsplit("/", 1)[-1])
    try:
        return date.fromisoformat(m.group(1)) if m else None
    except ValueError:
        return None


def check_staleness(lib):
    out = []
    cutoff = TODAY - timedelta(days=STALE_DAYS)
    for s, pg in sorted(lib.pages.items()):
        if pg["dir"] not in SCAN_DIRS:
            continue
        try:
            updated = date.fromisoformat(pg["fm"].get("updated", ""))
        except ValueError:
            continue
        dates = [d for d in map(source_date, parse_list(pg["fm"].get("sources", ""))) if d]
        if dates and updated < cutoff and (max(dates) - updated).days > STALE_DAYS:
            out.append(("staleness", pg["rel"],
                        f"updated {updated}; newest cited source {max(dates)} is more than {STALE_DAYS} days newer"))
    return out


def check_tag(lib):
    out = []
    for s, pg in sorted(lib.pages.items()):
        if pg["dir"] not in SCAN_DIRS:
            continue
        for tag in parse_list(pg["fm"].get("tags", "")):
            if tag not in lib.taxonomy:
                out.append(("tag", pg["rel"], f"tag '{tag}' is not in the SCHEMA.md taxonomy"))
    return out


def check_page_size(lib):
    return [("page-size", pg["rel"], f"{pg['lines']} lines > {MAX_PAGE_LINES}")
            for s, pg in sorted(lib.pages.items()) if pg["dir"] in SCAN_DIRS and pg["lines"] > MAX_PAGE_LINES]


def check_sha256_drift(lib):
    superseded = set()
    for f in lib.raw_files:
        fm, has = split_frontmatter(read(f))
        for v in parse_list(fm.get("supersedes", "")) if has else []:
            superseded.add(v.rsplit("/", 1)[-1])
    out = []
    for f in lib.raw_files:
        if f.name in superseded:
            continue  # a frozen predecessor carries its successor's stamp
        data = f.read_bytes()
        fm, has = split_frontmatter(data.decode("utf-8", "replace"))
        if not has or "sha256" not in fm:
            continue
        computed = hashlib.sha256(split_body_bytes(data)).hexdigest()
        if computed != fm["sha256"].strip():
            out.append(("sha256-drift", f.relative_to(lib.root).as_posix(),
                        f"stamped {fm['sha256'].strip()[:12]}... but body hashes to {computed[:12]}..."))
    return out


def check_log_rotation(lib):
    n = len(lib.log_entries())
    return [("log-rotation", "log.md", f"{n} entries > {MAX_LOG_ENTRIES}; rotate to log-YYYY.md")] if n > MAX_LOG_ENTRIES else []


CHECKS = (check_orphan, check_broken_link, check_contradiction, check_staleness, check_tag,
          check_page_size, check_sha256_drift, check_log_rotation)


def run(root, fix):
    lib = Library(root)
    plans = [(plan_frontmatter, apply_frontmatter), (plan_index, apply_index), (plan_log, apply_log)]
    fixable, applied = [], []
    for plan, apply in plans:
        items = plan(lib)
        if items and fix:
            apply(lib, items)
            applied += items
        else:
            fixable += items
    lib = Library(root) if applied else lib  # re-read: the report-only checks see the fixed tree
    findings = [f for chk in CHECKS for f in chk(lib)]

    counts = {}
    for item in applied:
        counts[item[0]] = counts.get(item[0], 0) + 1
    detail = ", ".join(f"{k} x{v}" for k, v in sorted(counts.items()))
    print(f"AUTO-FIXED: {len(applied)}" + (f" ({detail})" if detail else ""))
    if fixable:
        print("WOULD FIX:")
        for check, path, why, *_ in fixable:
            print(f"  {check}: {path} ({why})")
    if findings:
        print("REPORT ONLY:")
        for check, path, why in findings:
            print(f"  {check}: {path} ({why})")
    else:
        print("REPORT ONLY: none")
    total = len(fixable) + len(findings)
    if total:
        print(f"RESULT: FAIL - {total} report-only item(s)")
        return 1
    print("RESULT: OK")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="lint.py", description="Lint a library against its SCHEMA.md.",
                                epilog=f"The root has no default: --root DIR or {ENV_ROOT}.")
    p.add_argument("--root", metavar="DIR", help=f"library root (or set {ENV_ROOT})")
    p.add_argument("--fix", action="store_true", help="apply the fixable defects (default: only list them)")
    args = p.parse_args(argv)
    root = args.root or os.environ.get(ENV_ROOT)
    if not root:
        print(f"lint.py: no library root: pass --root DIR or set {ENV_ROOT}", file=sys.stderr)
        return 2
    try:
        return run(os.path.expanduser(root), args.fix)
    except UsageError as exc:
        print(f"lint.py: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"lint.py: cannot read the library: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
