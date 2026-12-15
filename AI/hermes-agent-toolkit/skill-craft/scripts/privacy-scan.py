#!/usr/bin/env python3
"""privacy-scan.py - fail when private data or secret-looking text is in this folder.

    python3 -I -B scripts/privacy-scan.py [--root DIR] [--terms-file FILE]

Scans every file under --root (the .git folder is skipped). Two kinds of check:

1. Generic patterns that contain no names: key and token prefixes, a long Bearer value, long
   tokens near a secret word, home-directory paths, email addresses, private network addresses
   (IPv4 and IPv6; the documentation ranges 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 and
   2001:db8::/32 are allowed) and long digit ids. They always run.
2. Forbidden terms, one per line (a line starting with # is a comment), case-insensitive, read from
   the file named by --terms-file or by the SC_TERMS_FILE variable. This script holds no word list
   of its own: keep that file outside the project.

Findings print as `file:line: kind` and never echo the matched text. Exit 0 clean, 1 findings,
2 usage error. Working files only, not git history. Standard library only.
"""

import argparse
import os
import re
import sys

ROOT_DEFAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_O = r"(?<![\d.])"          # an address does not start inside a longer dotted number
_E = r"(?![\d.])"           # nor continue into one

PATTERNS = (
    ("private key header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
    ("secret key prefix (sk)", re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}")),
    ("github token prefix", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{10,}|github_[A-Za-z0-9_]{10,}|pat_[A-Za-z0-9_]{10,})")),
    ("slack token prefix", re.compile(r"\bxox[bapors]-[A-Za-z0-9-]{8,}")),
    ("cloud access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16,}\b")),
    ("bearer value", re.compile(r"\bBearer[ \t]+[A-Za-z0-9._~+/=\-]{16,}")),
    ("long token near a secret word",
     re.compile(r"(?i)(?:key|token|secret|password)\w*[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9+/=_\\-]{32,}")),
    ("home directory path", re.compile(r"/(?:home|Users)/[A-Za-z0-9_.\-]+")),
    ("email address", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")),
    ("private IPv4 address", re.compile(
        _O + r"(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|"
        r"172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|"
        r"100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}|169\.254\.\d{1,3}\.\d{1,3})" + _E)),
    ("private IPv6 address", re.compile(r"(?i)(?<![0-9a-f:])(?:f[cd][0-9a-f]{2}|fe80):[0-9a-f:]*")),
    ("8-10 digit id", re.compile(r"(?<![\w.])\d{8,10}(?![\w.])")),
)
SKIP_DIRS = {".git"}


class UsageError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def load_terms(path):
    try:
        with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as f:
            terms = [t.strip().lower() for t in f if t.strip() and not t.lstrip().startswith("#")]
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
    if not os.path.isdir(root):
        raise UsageError(f"not a directory: {root}")
    files = list_files(root)
    terms = load_terms(terms_file) if terms_file else []
    if not terms:
        print("privacy-scan: no terms file; pattern checks only", file=sys.stderr)
    findings = []
    for rel in files:
        try:
            with open(os.path.join(root, rel), "rb") as f:
                text = f.read().decode("utf-8", "replace")
        except OSError:
            continue
        scan_text(rel, text, terms, findings)
    seen = []
    for item in findings:
        if item not in seen:
            seen.append(item)
            print("%s:%d: %s" % item)
    if seen:
        print(f"privacy-scan: FAILED ({len(seen)} finding(s))", file=sys.stderr)
        return 1
    print(f"privacy-scan: clean ({len(files)} file(s))")
    return 0


def main(argv=None):
    p = Parser(prog="privacy-scan.py")
    p.add_argument("--terms-file", default=os.environ.get("SC_TERMS_FILE"),
                   help="file of forbidden terms, one per line (default: $SC_TERMS_FILE)")
    p.add_argument("--root", default=ROOT_DEFAULT)
    try:
        args = p.parse_args(argv)
        return run(os.path.abspath(args.root), args.terms_file)
    except UsageError as exc:
        print(f"privacy-scan: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
