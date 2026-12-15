#!/usr/bin/env python3
"""doccheck.py - documentation checks for the plugin-rehearsal page. Standard library only.

    python3 -I -B scripts/doccheck.py [--root DIR] [--checks LIST] [--strict] [--strict-agents]

Checks (--checks takes a comma list; default is all): files, docs, tags, hygiene.
Findings print as `file:line: message`. Exit 0 clean, 1 findings, 2 usage error.

DESTRUCTIVE-BLOCK RULE (part of the `docs` check)
    In README.md and every docs/*.md except docs/GROUNDS.md, every fenced code block whose text
    contains `profile delete` (the two words, any run of spaces between them) must
      (i)  have as the nearest non-blank line directly above its opening fence a line that
           contains the word DESTRUCTIVE (uppercase; the line may be prose or a heading), and
      (ii) not contain ` -y` (space, dash, y) or `--yes` anywhere in its text.
    In docs/GROUNDS.md a fenced block is exempt (a captured help block) when its first
    non-blank line starts with `usage:` or ends with `--help`; any other block there that
    contains `profile delete` is held to (i) and (ii) like every other document.
    Blank lines between the DESTRUCTIVE line and the fence are fine; a second non-blank line
    between them is not. A block with no DESTRUCTIVE line above it at all (top of file) fails.
    An unclosed fence runs to the end of the file. Prose and inline code spans are not blocks.
    Findings are `file:line: ...` with the line of the opening fence, one per broken part.

DETECTION RULES (exact)

Documents. "The documents" are README.md and every docs/*.md that exists. A tree that holds
none of them passes. The tag check uses the same set; docs/GROUNDS.md is the dictionary
and is read for definitions, not checked for references or spans.

Fenced code blocks. A line that starts (after spaces or tabs) with three or more backticks or
tildes opens a fence; a line with the same character, at least as many times, closes it.
Lines inside a fence are skipped by the link check, the span rule and the reference rule.
Indented code blocks are not recognised. Inline code spans (text between equal-length
backtick runs on one line) are blanked out before links, tags and references are searched, so
a tag written inside a code span neither counts as a tag nor as a reference.

files   With --strict, each of README.md, LICENSE, NOTICE.md, CHANGELOG.md, docs/ADOPTION.md,
        docs/METHOD.md, docs/PITFALLS.md, docs/GROUNDS.md, docs/PRIVACY.md,
        scripts/check.sh, scripts/doccheck.py,
        scripts/privacy-scan.py must exist as files and tests/ as a folder; AGENTS.md too, only
        with --strict-agents as well.
docs    (1) Some line of the file, after folding whitespace, typographic apostrophes and case,
        contains one of two tested-on sentences: "tested on hermes v0.22.6 only, accessed
        2026-12-14; other versions are untested." (the page's own, D4 of the specification) or the
        short form "tested on hermes only; other targets follow the vendors' documented
        conventions and are untested." (that of the sibling pages, accepted so that either
        wording passes). (2) Every inline link
        [text](target), outside fences and code spans, whose target is not a URL scheme
        (`name:`) or a pure `#anchor` resolves to an existing file or folder relative to the
        document, ignoring `#...` and `?...`. (3) The destructive-block rule below.
tags    Tag syntax: `[docs: ID]` or `[help: ID]` (one or several IDs separated by commas or
        spaces), and the bare tags `[convention]` and `[observed]`.
        An ID is DEFINED in docs/GROUNDS.md by a table row whose first cell, or a heading
        (`#` to `######`) whose text, begins with a token shaped like KB5, CM3 or HELP-3
        (capital letter, capitals/digits, optional hyphen, digits; surrounding `*`, backticks
        and a trailing `:` `.` `,` `-` are stripped).
        (a) Every ID named in a `[docs: ...]` or `[help: ...]` tag in a document other than
            GROUNDS.md, outside fences and code spans, must be defined, else "dangling".
        (b) Every inline code span in such a document, outside fences, whose content starts with
            the word `hermes` followed by whitespace and more text (`hermes status`,
            `hermes --version`) must sit on a line that, with its code spans blanked out, still
            carries a `[docs: ID]`, `[help: ID]`, `[convention]` or `[observed]` tag. The tag
            must be on the SAME line as the span. A bare `hermes`, `hermes-agent` or a span that
            merely contains the word later is not a command span.
hygiene A file or folder anywhere under the root (the .git folder is skipped) named report.md,
        __pycache__, *.pyc, *.pyo, *.bak*, *~, *.orig, *.rej, *.swp, .env or .env.* is stray.
"""

import argparse
import os
import re
import sys

STRICT_SET = ("README.md", "LICENSE", "NOTICE.md", "CHANGELOG.md", "docs/ADOPTION.md", "docs/METHOD.md",
              "docs/PITFALLS.md", "docs/GROUNDS.md", "docs/PRIVACY.md",
              "scripts/check.sh", "scripts/doccheck.py", "scripts/privacy-scan.py", "tests/")
CHECKS = ("files", "docs", "tags", "hygiene")
SENTENCES = ("tested on hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.",
             "tested on hermes only; other targets follow the vendors' documented conventions and are untested.")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
REF = re.compile(r"\[(docs|help):\s*([^\]]*)\]")
BARE_TAG = re.compile(r"\[(?:convention|observed)\]")
ID_SHAPE = re.compile(r"^[A-Z][A-Z0-9]*-?[0-9]+$")
DELETE = re.compile(r"profile\s+delete")
DESTRUCTIVE = re.compile(r"\bDESTRUCTIVE\b")
HERMES_SPAN = re.compile(r"^hermes\s+\S")
STRAY_NAME = re.compile(r"^(report\.md|__pycache__|.*\.py[co]|.*\.bak.*|.*~|.*\.orig|.*\.rej|.*\.swp|\.env|\.env\..*)$")


class UsageError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def read(root, rel):
    with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as f:
        return f.read()


def document_names(root):
    names = [n for n in ("README.md",) if os.path.isfile(os.path.join(root, n))]
    d = os.path.join(root, "docs")
    if os.path.isdir(d):
        names += sorted("docs/" + n for n in os.listdir(d) if n.endswith(".md") and os.path.isfile(os.path.join(d, n)))
    return names


def prose_lines(text):
    """Yield (line number, line) for every line outside fenced code blocks."""
    fence = None
    for n, line in enumerate(text.split("\n"), 1):
        m = FENCE.match(line)
        if m:
            run = m.group(1)
            if fence is None:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield n, line


def fenced_blocks(text):
    """Yield (opening fence line number, lines above it, lines inside) for every fenced block."""
    lines = text.split("\n")
    fence, start, body = None, 0, []
    for n, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if fence is None:
            if m:
                fence, start, body = m.group(1), n, []
        elif m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
            yield start, lines[:start - 1], body
            fence = None
        else:
            body.append(line)
    if fence is not None:
        yield start, lines[:start - 1], body


def is_help_block(body):
    first = next((l.strip() for l in body if l.strip()), "")
    return first.startswith("usage:") or first.endswith("--help")


def check_destructive(name, text):
    problems = []
    for start, above, body in fenced_blocks(text):
        joined = "\n".join(body)
        if not DELETE.search(joined) or (name == "docs/GROUNDS.md" and is_help_block(body)):
            continue
        nearest = next((l for l in reversed(above) if l.strip()), "")
        if not DESTRUCTIVE.search(nearest):
            problems.append((name, start, "profile delete block lacks a DESTRUCTIVE line directly above it"))
        if " -y" in joined or "--yes" in joined:
            problems.append((name, start, "profile delete block contains -y or --yes"))
    return problems


def blank_spans(line):
    return SPAN.sub(" ", line)


def check_files(root, strict, strict_agents):
    if not strict:
        return [], "no strict set demanded"
    wanted = list(STRICT_SET) + (["AGENTS.md"] if strict_agents else [])
    def present(name):
        path = os.path.join(root, name)
        return os.path.isdir(path) if name.endswith("/") else os.path.isfile(path)

    return [("", 0, f"strict: {n} is missing") for n in wanted if not present(n)], \
        f"{len(wanted)} required item(s)"


def check_docs(root):
    problems = []
    names = document_names(root)
    for name in names:
        text = read(root, name)
        folded = [" ".join(l.replace("\u2019", "'").lower().split()) for l in text.split("\n")]
        if not any(s in l for l in folded for s in SENTENCES):
            problems.append((name, 0, "lacks the tested-on sentence on one line"))
        for n, line in prose_lines(text):
            for target in LINK.findall(blank_spans(line)):
                if re.match(r"^([a-z][a-z0-9+.\-]*:|#)", target, re.I):
                    continue
                rel = target.split("#", 1)[0].split("?", 1)[0]
                if rel and not os.path.exists(os.path.join(root, os.path.dirname(name), rel)):
                    problems.append((name, n, f"broken link {target}"))
        problems += check_destructive(name, text)
    return problems, f"{len(names)} present"


def defined_ids(root):
    path = os.path.join(root, "docs", "GROUNDS.md")
    if not os.path.isfile(path):
        return set()
    ids = set()
    for _, line in prose_lines(read(root, "docs/GROUNDS.md")):
        s = line.strip()
        m = re.match(r"^#{1,6}\s+(.*)$", s)
        if m:
            text = m.group(1)
        elif s.startswith("|"):
            text = s.strip("|").split("|", 1)[0]
        else:
            continue
        parts = text.strip().split()
        if parts:
            token = parts[0].strip("*`").rstrip(":.,-").strip("*`")
            if ID_SHAPE.match(token):
                ids.add(token)
    return ids


def check_tags(root):
    problems = []
    defined = defined_ids(root)
    names = [n for n in document_names(root) if n != "docs/GROUNDS.md"]
    for name in names:
        for n, line in prose_lines(read(root, name)):
            bare = blank_spans(line)
            for kind, body in REF.findall(bare):
                for ref in re.split(r"[,\s]+", body.strip()):
                    if ref and ref not in defined:
                        problems.append((name, n, f"dangling [{kind}: {ref}]"))
            tagged = bool(REF.search(bare) or BARE_TAG.search(bare))
            if not tagged:
                for m in SPAN.finditer(line):
                    if HERMES_SPAN.match(m.group(2).strip()):
                        problems.append((name, n, "untagged `hermes ...` span"))
                        break
    return problems, f"{len(names)} document(s), {len(defined)} id(s) defined"


def check_hygiene(root):
    problems = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x != ".git")
        for n in sorted(dirs + files):
            if STRAY_NAME.match(n):
                problems.append(("", 0, "stray file: " + os.path.relpath(os.path.join(d, n), root)))
    return problems, "stray-file scan"


def main(argv=None):
    p = Parser(prog="doccheck.py")
    p.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    p.add_argument("--checks", default=",".join(CHECKS), help="comma list of: " + ", ".join(CHECKS))
    p.add_argument("--strict", action="store_true", help="demand the complete file set")
    p.add_argument("--strict-agents", action="store_true", help="with --strict, demand AGENTS.md too")
    try:
        args = p.parse_args(argv)
        chosen = [c.strip() for c in args.checks.split(",") if c.strip()]
        unknown = [c for c in chosen if c not in CHECKS]
        if unknown or not chosen:
            raise UsageError("unknown check: " + ", ".join(unknown or ["(none given)"]))
        root = os.path.abspath(args.root)
        if not os.path.isdir(root):
            raise UsageError(f"not a directory: {root}")
    except UsageError as exc:
        print(f"doccheck: {exc}", file=sys.stderr)
        return 2
    runners = {"files": lambda: check_files(root, args.strict, args.strict_agents),
               "docs": lambda: check_docs(root), "tags": lambda: check_tags(root),
               "hygiene": lambda: check_hygiene(root)}
    total = 0
    for name in chosen:
        problems, note = runners[name]()
        for f, n, msg in problems:
            print(f"{f}:{n}: {msg}" if n else (f"{f}: {msg}" if f else msg))
        print(f"doccheck {name}: " + (f"FAILED ({len(problems)})" if problems else f"ok ({note})"))
        total += len(problems)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
