#!/usr/bin/env python3
"""cardcheck.py - check the SHAPE of a delegation card or gate file.

    python3 -I -B tools/delegation/cardcheck.py --kind {card|gate} PATH [PATH ...]

Prints `PASS <path>` for a valid file, or one line per problem,
`FAIL <path>:<line>: <RULE>: <message>`, then a last line `RESULT: OK` or
`RESULT: INVALID`. Exit 0: every file valid. Exit 1: at least one invalid
(an empty file counts). Exit 2: bad usage or unreadable input (missing path,
a directory, not UTF-8, no PATH); nothing is checked in that case.

It checks shape only (headings, header lines, fenced blocks, listed words). It
cannot tell whether a card is good, only whether it has the parts a worker
needs. HTML comments are ignored everywhere. Stdlib only; reads the named
files; no network; writes nothing.

Rules (card): D1 title, D2 Execution line, D3 Round line, D4 required
sections, D5 acceptance blocks each followed by an `Expected:` line.
Gate: D1, D3, D4 (Acceptance, Decision), D5, G1 (Decision names ship, fix
and escalate).
"""

import argparse
import re
import sys

CARD_SECTIONS = ("Request", "Goal", "Context", "Acceptance", "Workspace", "Output contract")
GATE_SECTIONS = ("Acceptance", "Decision")
DECISION_WORDS = ("ship", "fix", "escalate")

COMMENT = re.compile(r"<!--.*?-->", re.S)
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
TITLE = re.compile(r"^# +\S")
HEADING = re.compile(r"^## +(.*?)\s*$")
EXEC_VALUE = re.compile(r"^(solo|team|team \(lane: *(.*\S.*)\))$")
ROUND_VALUE = re.compile(r"^[1-9][0-9]*$")
EXPECTED = re.compile(r"^Expected:[ \t]*\S")


class InputError(Exception):
    pass


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except IsADirectoryError:
        raise InputError("is a directory")
    except OSError as exc:
        raise InputError(exc.strerror or "cannot read")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("not valid UTF-8")


def strip_comments(text):
    """Blank every HTML comment but keep its newlines, so line numbers hold."""
    return COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def split_lines(text):
    return strip_comments(text).replace("\r\n", "\n").replace("\r", "\n").split("\n")


def parse(lines):
    """Return (title_index, header_lines, sections) from comment-free lines.

    header_lines: [(lineno, text)] between the title and the first `## `.
    sections: [(name, heading_lineno, [(lineno, text)])] in file order.
    Headings inside fenced blocks are body text, not headings.
    """
    title = next((i for i, l in enumerate(lines) if l.strip()), None)
    header, sections = [], []
    fence = None
    for i, line in enumerate(lines):
        if title is None or i <= title:
            continue
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = (mark[0], len(mark))
            elif mark[0] == fence[0] and len(mark) >= fence[1]:
                fence = None
        elif fence is None:
            h = HEADING.match(line)
            if h:
                sections.append((h.group(1), i + 1, []))
                continue
        (sections[-1][2] if sections else header).append((i + 1, line))
    return title, header, sections


def header_values(header, key):
    prefix = key + ":"
    return [(n, l[len(prefix):].strip()) for n, l in header if l.startswith(prefix)]


def check_title(lines, title, problems):
    if title is None:
        problems.append((1, "D1", "file is empty; expected a first line `# <title>`"))
    elif not TITLE.match(lines[title]):
        problems.append((title + 1, "D1", "first line must be `# ` followed by a title"))


def check_execution(header, problems):
    found = header_values(header, "Execution")
    if len(found) != 1:
        line = found[1][0] if len(found) > 1 else 1
        problems.append((line, "D2", f"need exactly one `Execution:` line in the header, found {len(found)}"))
        return
    n, value = found[0]
    if not EXEC_VALUE.match(value):
        why = "lane text is empty or the value is not recognised"
        problems.append((n, "D2", f"Execution must be `solo`, `team` or `team (lane: <name>)`; {why}"))


def check_round(header, problems):
    found = header_values(header, "Round")
    if len(found) != 1:
        line = found[1][0] if len(found) > 1 else 1
        problems.append((line, "D3", f"need exactly one `Round:` line in the header, found {len(found)}"))
        return
    n, value = found[0]
    if not ROUND_VALUE.match(value):
        problems.append((n, "D3", "Round must be a positive integer"))


def check_sections(sections, required, problems):
    """D4: each required section exactly once, with a non-blank line below it."""
    for name in required:
        hits = [s for s in sections if s[0] == name]
        if not hits:
            problems.append((1, "D4", f"missing section `## {name}`"))
            continue
        if len(hits) > 1:
            problems.append((hits[1][1], "D4", f"section `## {name}` appears {len(hits)} times"))
            continue
        if not any(t.strip() for _, t in hits[0][2]):
            problems.append((hits[0][1], "D4", f"section `## {name}` is empty"))


def fenced_blocks(body):
    """Return [(open_lineno, close_lineno or None)] for the fenced blocks of a body."""
    blocks, fence, start = [], None, None
    for n, line in body:
        m = FENCE.match(line)
        if not m:
            continue
        mark = m.group(1)
        if fence is None:
            fence, start = (mark[0], len(mark)), n
        elif mark[0] == fence[0] and len(mark) >= fence[1]:
            blocks.append((start, n))
            fence = None
    if fence is not None:
        blocks.append((start, None))
    return blocks


def check_acceptance(sections, problems):
    hits = [s for s in sections if s[0] == "Acceptance"]
    if not hits:
        return  # D4 already reported the missing section
    _, at, body = hits[0]
    blocks = fenced_blocks(body)
    if not blocks:
        problems.append((at, "D5", "Acceptance needs at least one fenced code block with a runnable command"))
        return
    for i, (start, end) in enumerate(blocks):
        if end is None:
            problems.append((start, "D5", "fenced block is never closed"))
            continue
        stop = blocks[i + 1][0] if i + 1 < len(blocks) else None
        between = [t for n, t in body if n > end and (stop is None or n < stop)]
        if not any(EXPECTED.match(t) for t in between):
            problems.append((start, "D5", "fenced block is not followed by an `Expected:` line with text"))


def check_decision(sections, problems):
    hits = [s for s in sections if s[0] == "Decision"]
    if len(hits) != 1:
        return  # D4 already reported it
    text = "\n".join(t for _, t in hits[0][2]).lower()
    for word in DECISION_WORDS:
        if not re.search(r"\b%s\b" % word, text):
            problems.append((hits[0][1], "G1", f"Decision must mention `{word}`"))


def check_text(text, kind):
    lines = split_lines(text)
    title, header, sections = parse(lines)
    problems = []
    check_title(lines, title, problems)
    if title is None:
        return problems  # an empty file has one problem, not seven
    if kind == "card":
        check_execution(header, problems)
        check_round(header, problems)
        check_sections(sections, CARD_SECTIONS, problems)
    else:
        check_round(header, problems)
        check_sections(sections, GATE_SECTIONS, problems)
    check_acceptance(sections, problems)
    if kind == "gate":
        check_decision(sections, problems)
    return sorted(problems)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cardcheck.py", description="Check the shape of a delegation card or gate file.")
    parser.add_argument("--kind", choices=("card", "gate"), required=True)
    parser.add_argument("paths", metavar="PATH", nargs="+")
    args = parser.parse_args(argv)
    texts, bad = [], False
    for path in args.paths:
        try:
            texts.append((path, read_text(path)))
        except InputError as exc:
            print(f"cardcheck: {path}: {exc}", file=sys.stderr)
            bad = True
    if bad:
        return 2
    invalid = False
    for path, text in texts:
        problems = check_text(text, args.kind)
        if problems:
            invalid = True
            for line, rule, message in problems:
                print(f"FAIL {path}:{line}: {rule}: {message}")
        else:
            print(f"PASS {path}")
    print("RESULT: INVALID" if invalid else "RESULT: OK")
    return 1 if invalid else 0


if __name__ == "__main__":
    sys.exit(main())
