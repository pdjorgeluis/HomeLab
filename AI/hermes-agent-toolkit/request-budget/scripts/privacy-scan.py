#!/usr/bin/env python3
"""privacy-scan.py - fail if private data or secret-looking text is in the repo.

    python3 -I -B scripts/privacy-scan.py [--terms-file FILE] [--root DIR]

Scans every non-ignored file under --root. Fails (exit 1) when it finds a term
from the terms file (one per line, case-insensitive; supplied externally, never
stored in the repo) or a secret-looking pattern. Findings print as
`file:line: kind` and never echo the matched text. Exit 0 clean, 1 findings,
2 usage error.

Patterns only; the terms file is external. This is the card-1 stub: it scans
working files only, not git history.
"""

import argparse
import os
import re
import sys

ROOT_DEFAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATTERNS = (
    ("private key header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("secret key prefix (sk)", re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}")),
    ("github token prefix", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{10,}|github_[A-Za-z0-9_]{10,}|pat_[A-Za-z0-9_]{10,})")),
    ("slack token prefix", re.compile(r"\bxox[bapors]-[A-Za-z0-9-]{8,}")),
    ("long token near a secret word",
     re.compile(r"(?i)(?:key|token|secret|password)\w*[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9+/=_\\-]{32,}")),
    ("home directory path", re.compile(r"/home/[A-Za-z0-9_.\-]+")),
    ("email address", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")),
    ("private IPv4 address", re.compile(
        r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|"
        r"172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")),
    ("8-10 digit id", re.compile(r"\b\d{8,10}\b")),
)
SKIP_DIRS = {".git", "__pycache__"}


class UsageError(Exception):
    pass


def load_terms(path):
    try:
        with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as f:
            terms = [t.strip().lower() for t in f if t.strip()]
    except OSError as exc:
        raise UsageError(f"cannot read terms file: {exc.strerror}")
    if not terms:
        raise UsageError("terms file has no terms")
    return terms


def scan_text(label, text, terms, findings):
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for term in terms:
            if term in low:
                findings.append((label, n, "forbidden term"))
        for kind, rx in PATTERNS:
            if rx.search(line):
                findings.append((label, n, kind))


def list_files(root):
    out = []
    for d, dirs, names in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for n in names:
            out.append(os.path.relpath(os.path.join(d, n), root))
    return sorted(out)


def run(root, terms_file):
    files = list_files(root)
    terms = load_terms(terms_file) if terms_file else []
    if not terms:
        print("privacy-scan: no terms file; pattern checks only", file=sys.stderr)
    findings = []
    for rel in files:
        path = os.path.join(root, rel)
        try:
            with open(path, "rb") as f:
                text = f.read().decode("utf-8", "replace")
        except OSError:
            continue
        scan_text(rel, text, terms, findings)
    seen = set()
    for label, n, kind in findings:
        if (label, n, kind) not in seen:
            seen.add((label, n, kind))
            print(f"{label}:{n}: {kind}")
    if seen:
        print(f"privacy-scan: FAILED ({len(seen)} finding(s))", file=sys.stderr)
        return 1
    print(f"privacy-scan: clean ({len(list_files(root))} file(s))")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="privacy-scan.py")
    p.add_argument("--terms-file", default=os.environ.get("RB_TERMS_FILE"))
    p.add_argument("--root", default=ROOT_DEFAULT)
    args = p.parse_args(argv)
    try:
        return run(os.path.abspath(args.root), args.terms_file)
    except UsageError as exc:
        print(f"privacy-scan: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
