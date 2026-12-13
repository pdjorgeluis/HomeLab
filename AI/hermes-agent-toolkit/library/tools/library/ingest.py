#!/usr/bin/env python3
"""ingest.py - land one source file in the library's raw layer.

    python3 -I -B ingest.py FILE --kind KIND --source SOURCE
                [--deliverable PATH] [--date YYYY-MM-DD] [--supersedes RAWPATH]
                [--dry-run] [--root DIR]
    python3 -I -B ingest.py --self-test

One job: hash the source's body under a pinned reading (the bytes after the
closing `---` fence, leading blank lines stripped; a file with no frontmatter
hashes whole), put a small frontmatter block in front (source, deliverable when
given, ingested, sha256, supersedes when given) and write it to
`raw/<kind>/YYYY-MM-DD-slug.md` under the library root.

The raw layer is immutable. An identical body already in the kind directory is a
no-op ("unchanged"); a different body under an existing target path is a
refusal, never an overwrite. The tool writes only under `raw/`.

The library root has no default: pass `--root DIR` or set `LIBRARY_ROOT`.
Neither set is a usage error (exit 2).

The tool does not run a conversation. Discussing a source's takeaways with a
human before pages land is a rule in the curation skill, which you can change;
this script only files the raw copy.

Exit codes: 0 ingested, unchanged or dry-run; 2 refused or usage error;
1 unexpected error. Stdlib only. No network.
"""

import argparse
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# A default, not a rule: change this tuple to use other raw kinds.
KINDS = ("articles", "papers", "reports", "assets")
ENV_ROOT = "LIBRARY_ROOT"
EXIT_REFUSE = 2


class Refused(Exception):
    pass


def split_body(data):
    """Bytes after the closing `---` fence, leading blank lines stripped; no
    frontmatter means the whole file. Fence lines may end in CR."""
    lines = data.split(b"\n")
    if lines and lines[0].rstrip(b"\r") == b"---":
        for i in range(1, len(lines)):
            if lines[i].rstrip(b"\r") == b"---":
                body = lines[i + 1:]
                while body and body[0].strip() == b"":
                    body.pop(0)
                return b"\n".join(body)
    return data


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def slugify(stem):
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


def make_slug(path, body):
    return slugify(path.stem) or sha256_hex(body)[:12]


_PLAIN = re.compile(r"^[A-Za-z0-9_/~][A-Za-z0-9_./@:+%?=&~,() -]*$")


def yaml_scalar(value):
    """A plain scalar when safe, else a double-quoted one."""
    if _PLAIN.match(value) and ": " not in value and " #" not in value and not value.endswith((" ", ":")):
        return value
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_frontmatter(source, deliverable, ingested, digest, supersedes):
    fields = [("source", source)]
    if deliverable:
        fields.append(("deliverable", deliverable))
    fields.append(("ingested", ingested))
    fields.append(("sha256", digest))
    if supersedes:
        fields.append(("supersedes", supersedes))
    block = "\n".join(["---"] + [f"{k}: {yaml_scalar(v)}" for k, v in fields] + ["---"])
    return (block + "\n").encode("utf-8")


def find_by_body_hash(kind_dir, digest):
    if not kind_dir.is_dir():
        return None
    for cand in sorted(kind_dir.rglob("*")):
        if not cand.is_file():
            continue
        try:
            if sha256_hex(split_body(cand.read_bytes())) == digest:
                return cand
        except OSError as exc:
            print(f"warning: cannot read {cand}: {exc.strerror}", file=sys.stderr)
    return None


def resolve_root(arg):
    raw = arg or os.environ.get(ENV_ROOT)
    if not raw:
        raise Refused(f"no library root: pass --root DIR or set {ENV_ROOT}")
    root = Path(raw).expanduser()
    if not root.is_dir():
        raise Refused(f"library root is not a directory: {root}")
    return root


def run_ingest(args):
    src = Path(args.file).expanduser()
    if not src.is_file():
        raise Refused(f"input file not found: {src}")
    data = src.read_bytes()
    if not data:
        raise Refused(f"empty input: {src}")
    if args.kind not in KINDS:
        raise Refused(f"unknown --kind {args.kind!r}; expected one of {', '.join(KINDS)}")
    if args.date:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
            raise Refused(f"--date must be YYYY-MM-DD, got {args.date!r}")
        try:
            dt.date.fromisoformat(args.date)
        except ValueError:
            raise Refused(f"--date must be a real calendar date, got {args.date!r}")
    root = resolve_root(args.root)
    body = split_body(data)
    if not body:
        raise Refused(f"empty body after the closing fence (nothing to ingest): {src}")
    digest = sha256_hex(body)
    day = args.date or dt.date.fromtimestamp(src.stat().st_mtime).isoformat()
    kind_dir = root / "raw" / args.kind
    target = (kind_dir / f"{day}-{make_slug(src, body)}.md").resolve()
    if (root / "raw").resolve() not in target.parents:
        raise Refused(f"target escapes raw/: {target}")

    existing = find_by_body_hash(kind_dir, digest)
    if existing is not None:
        if args.dry_run:
            print(f"dry-run: target={target} sha256={digest} action=unchanged (identical body already at {existing})")
        else:
            print(f"unchanged: {existing}")
        return 0
    if target.exists():
        raise Refused(
            "target exists with different content (raw is immutable; there is no overwrite path)\n"
            f"  target: {target}\n  input:  {src}\n  sha256: {digest}\n"
            f"to publish a revision, ingest again with a new --date or file name and pass --supersedes {target}")
    if args.dry_run:
        print(f"dry-run: target={target} sha256={digest} action=ingest")
        return 0
    front = build_frontmatter(args.source, args.deliverable, dt.date.today().isoformat(), digest, args.supersedes)
    kind_dir.mkdir(parents=True, exist_ok=True)
    target.write_bytes(front + body)
    print(f"ingested: {target} sha256={digest}")
    return 0


# --- self-test: four cases, a sandbox library, nothing real touched -------------------

FIXTURE_A = b"---\nsource: fixture://a\n---\n\nFixture A known body.\n"
BODY_A = b"Fixture A known body.\n"
# Pinned independently of this tool: printf 'Fixture A known body.\n' | sha256sum
PINNED_A = "0c3f4a911a196ba659c4750cecbe0443162e1bbe695acb60b0feabe124937535"
FIXTURE_B = b"A plain note with no frontmatter.\nSecond line.\n"
# Pinned independently: printf 'A plain note with no frontmatter.\nSecond line.\n' | sha256sum
PINNED_B = "4dbe88203058107da08efeeb1fc5ab0d88f18ed914f9b6fe51ef46802e15ddd5"


def _tool(sandbox, *cli):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LIBRARY_ROOT": str(sandbox)}
    return subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), *map(str, cli)],
                          capture_output=True, text=True, env=env, cwd=str(sandbox))


def run_self_test():
    print("ingest self-test: four cases against a sandbox library (temp directory)")
    sandbox = Path(tempfile.mkdtemp(prefix="library-ingest-selftest-"))
    inputs = sandbox / "_in"
    inputs.mkdir()
    failures = []

    def report(case, ok, detail):
        print(f"SELF-TEST {case}: {'PASS' if ok else 'FAIL'} - {detail}")
        if not ok:
            failures.append(case)

    try:
        fa, fb = inputs / "fixture-a.md", inputs / "fixture-b.md"
        fa.write_bytes(FIXTURE_A)
        fb.write_bytes(FIXTURE_B)
        ta = sandbox / "raw" / "articles" / "2026-01-01-fixture-a.md"
        tb = sandbox / "raw" / "reports" / "2026-01-01-fixture-b.md"
        common = ("--source", "fixture://x", "--date", "2026-01-01")

        r = _tool(sandbox, fa, "--kind", "articles", *common)
        ok = r.returncode == 0 and ta.is_file() and r.stdout.strip() == f"ingested: {ta.resolve()} sha256={PINNED_A}"
        ok = ok and split_body(ta.read_bytes()) == BODY_A and f"sha256: {PINNED_A}" in ta.read_text()
        report("case-a with-frontmatter", ok, f"body-only digest {PINNED_A[:12]}")

        r = _tool(sandbox, fb, "--kind", "reports", *common)
        ok = r.returncode == 0 and tb.is_file() and sha256_hex(FIXTURE_B) == PINNED_B
        ok = ok and split_body(tb.read_bytes()) == FIXTURE_B and f"sha256: {PINNED_B}" in tb.read_text()
        report("case-b no-frontmatter", ok, f"whole-file digest {PINNED_B[:12]}")

        before = ta.read_bytes()
        r = _tool(sandbox, fa, "--kind", "articles", *common)
        ok = r.returncode == 0 and r.stdout.startswith("unchanged:") and ta.read_bytes() == before
        report("case-c re-ingest-no-op", ok, f"stdout {r.stdout.strip()[:40]!r}")

        revised = inputs / "fixture-a.md"
        revised.write_bytes(b"---\nsource: fixture://a\n---\n\nFixture A known body - REVISED.\n")
        r = _tool(sandbox, revised, "--kind", "articles", *common)
        ok = r.returncode == EXIT_REFUSE and "supersedes" in r.stderr and ta.read_bytes() == before
        report("case-d same-slug-different-body", ok, f"exit {r.returncode}; existing raw untouched")

        print(f"SELF-TEST: {4 - len(failures)}/4 PASS" + (f" - FAILED: {', '.join(failures)}" if failures else ""))
        return 1 if failures else 0
    finally:
        if failures:
            print(f"sandbox kept for inspection: {sandbox}")
        else:
            shutil.rmtree(sandbox, ignore_errors=True)


def build_parser():
    p = argparse.ArgumentParser(
        prog="ingest.py",
        description="Land a source file in the library's raw layer: body-only sha256, safe to re-run, "
                    "never overwrites.",
        epilog=f"The root has no default: --root DIR or {ENV_ROOT}. Kinds (a changeable default): "
               + ", ".join(KINDS) + ".")
    p.add_argument("file", nargs="?", help="source file to ingest")
    p.add_argument("--kind", help="raw kind directory: " + ", ".join(KINDS))
    p.add_argument("--source", help="where the source came from (a URL or a path)")
    p.add_argument("--deliverable", help="the original file, when there is one")
    p.add_argument("--date", help="date in the file name, YYYY-MM-DD (default: the file's modified date)")
    p.add_argument("--supersedes", help="raw path this version replaces (written only when passed)")
    p.add_argument("--dry-run", action="store_true", help="print the decision, write nothing")
    p.add_argument("--root", metavar="DIR", help=f"library root (or set {ENV_ROOT})")
    p.add_argument("--self-test", action="store_true", help="run the four-case self-test in a sandbox")
    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    for need, flag in ((args.file, "FILE"), (args.kind, "--kind"), (args.source, "--source")):
        if not need:
            parser.error(f"{flag} is required")
    try:
        return run_ingest(args)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return EXIT_REFUSE


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:  # unexpected: say so plainly, exit 1
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(1)
