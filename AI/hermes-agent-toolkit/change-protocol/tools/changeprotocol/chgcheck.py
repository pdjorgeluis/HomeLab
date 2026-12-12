#!/usr/bin/env python3
"""chgcheck.py - shape-only checker for change-protocol records.

    python3 -I -B chgcheck.py --kind {entry|runbook|changelog} PATH [PATH ...]

Checks that a changelog entry, a changelog, or a rollback runbook has the
required parts. It never judges whether a command is real or safe.

Output: `PASS <path>` or one `FAIL <path>:<line>: <RULE>: <message>` per
problem, then a last line `RESULT: OK` or `RESULT: INVALID`.
Exit 0 every file valid; 1 at least one file invalid (an empty file is
invalid); 2 bad usage or unreadable input (no PATH, a missing path, a
directory, a file that is not UTF-8). On exit 2 nothing is checked.
Stdlib only; reads only the named files; writes nothing.

Rules: E1 entry heading, E2 five fields, E3 undo is runnable, E4 entry count,
C1 newest first, C2 stray headings, R1 title, R2 sections, R3 numbering,
R4 one command per step, R5 no chained commands. See docs/WORKFLOW.md.
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

KINDS = ("entry", "runbook", "changelog")
FIELDS = ("What", "Why", "Scope", "Verification", "Undo")

FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})([^`]*)$")
H2_RE = re.compile(r"^## (.*)$")
DATE_HEAD_RE = re.compile(r"^([0-9]{4}-[0-9]{2}-[0-9]{2})(.*)$")
SEP_RE = re.compile(r"^[ \t]+[-\u2013\u2014](?:[ \t]+(.*))?$")
FIELD_RE = re.compile(r"^(?:[-*+][ \t]+)?\*\*(" + "|".join(FIELDS) + r"):\*\*(.*)$")
RUNBOOK_PATH_RE = re.compile(
    r"(?<![\w./~\-])(?:[\w.\-]+/)*runbooks/(?:[\w.\-]+/)*[\w.\-]+\.md(?![\w])")
NUMBERED_CMD_RE = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?[0-9]+[.)][ \t]+.*`[^`\n]+`")
STEP_RE = re.compile(r"^([0-9]+)[.)][ \t]+(.*)$")


class Usage(Exception):
    """Bad usage or unreadable input (exit 2)."""


def strip_html_comments(lines):
    """Blank out <!-- ... --> (outside fenced blocks), keeping line numbers."""
    out, in_comment, fence = [], False, None
    for line in lines:
        if not in_comment:
            m = FENCE_RE.match(line)
            if fence is not None:
                if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] \
                        and not m.group(2).strip():
                    fence = None
                out.append(line)
                continue
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                out.append(line)
                continue
        res, i = [], 0
        while i < len(line):
            if in_comment:
                j = line.find("-->", i)
                if j < 0:
                    i = len(line)
                else:
                    in_comment, i = False, j + 3
            else:
                j = line.find("<!--", i)
                if j < 0:
                    res.append(line[i:])
                    i = len(line)
                else:
                    res.append(line[i:j])
                    in_comment, i = True, j + 4
        out.append("".join(res))
    return out


def fence_map(lines):
    """Return (flags, blocks). flags[i] is True on fence lines and inside them;
    blocks is [(open_idx, close_idx or None)]."""
    flags, blocks, fence, start = [False] * len(lines), [], None, 0
    for i, line in enumerate(lines):
        m = FENCE_RE.match(line)
        if fence is None:
            if m:
                fence, start = (m.group(1)[0], len(m.group(1))), i
                flags[i] = True
            continue
        flags[i] = True
        if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] \
                and not m.group(2).strip():
            blocks.append((start, i))
            fence = None
    if fence is not None:
        blocks.append((start, None))
    return flags, blocks


def prepare(text):
    text = text[1:] if text.startswith("\ufeff") else text
    lines = [ln[:-1] if ln.endswith("\r") else ln for ln in text.split("\n")]
    lines = strip_html_comments(lines)
    return lines, fence_map(lines)[0]


def snip(s, n=40):
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n - 3] + "..."


# ---------------------------------------------------------------- entries

def parse_heading(rest):
    """rest is the text after '## '. Return (date or None, problem or None, is_entry)."""
    m = DATE_HEAD_RE.match(rest)
    if not m:
        return None, None, False
    day = m.group(1)
    try:
        date = datetime.date(int(day[:4]), int(day[5:7]), int(day[8:]))
    except ValueError:
        return None, f"date {day} is not a real calendar date", True
    s = SEP_RE.match(m.group(2))
    if not s:
        return date, "heading needs ' - ', ' \u2013 ' or ' \u2014 ' after the date", True
    if not (s.group(1) or "").strip():
        return date, "entry title is empty", True
    return date, None, True


def check_entries(kind, lines, infence):
    found = []
    heads = []  # (index, rest)
    for i, line in enumerate(lines):
        m = H2_RE.match(line)
        if m and not infence[i]:
            heads.append((i, m.group(1)))
    entries, last_date = [], None
    for n, (i, rest) in enumerate(heads):
        date, problem, is_entry = parse_heading(rest)
        if not is_entry and kind == "changelog":
            found.append((i + 1, "C2", f"heading '{snip(rest)}' is not an entry heading"))
            continue
        entries.append(i)
        if not is_entry:
            found.append((i + 1, "E1", "heading must be '## YYYY-MM-DD - title'"))
        elif problem:
            found.append((i + 1, "E1", problem))
        if date is not None:
            if kind == "changelog" and last_date is not None and date > last_date:
                found.append((i + 1, "C1", f"{date} is later than the entry above it "
                                           f"({last_date}); newest first"))
            last_date = date
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        found += check_fields(lines, infence, i, end)
    if kind == "entry" and len(entries) > 1:
        found.append((entries[1] + 1, "E4", f"an entry file holds exactly one entry; found {len(entries)}"))
    if not entries:
        found.append((1, "E4", "no entry found" if kind == "entry"
                      else "a changelog needs at least one entry"))
    return found


def check_fields(lines, infence, head, end):
    found, seen = [], {}
    current = None
    for i in range(head + 1, end):
        m = FIELD_RE.match(lines[i]) if not infence[i] else None
        if m:
            name = m.group(1)
            if name in seen:
                found.append((i + 1, "E2", f"{name} appears more than once"))
                current = None
                continue
            current = seen[name] = {"line": i + 1, "value": [m.group(2)]}
        elif current is not None:
            current["value"].append(lines[i])
    for name in FIELDS:
        if name not in seen:
            found.append((head + 1, "E2", f"missing field **{name}:**"))
            continue
        value = seen[name]["value"]
        if not "".join(value).strip():
            found.append((seen[name]["line"], "E2", f"{name} is empty"))
        elif name == "Undo":
            blob = "\n".join(value)
            if not (RUNBOOK_PATH_RE.search(blob)
                    or any(NUMBERED_CMD_RE.match(v) for v in value)):
                found.append((seen[name]["line"], "E3",
                              "Undo needs a runbooks/*.md path or a numbered step with a `command`"))
    return found


# ---------------------------------------------------------------- runbooks

TITLE_RE = re.compile(r"^# +\S")
SECTION_RE = re.compile(r"^##[ \t]+(Steps|Confirm)[ \t]*$")


def chained_operator(cmd):
    """Return the first unquoted `&&`, `||` or `;` in one command line (or
    'trailing backslash'), else None. Quotes and backslash escapes are honoured;
    an unquoted `#` at a word start begins a comment."""
    quote, i, n = None, 0, len(cmd)
    while i < n:
        c = cmd[i]
        if quote == "'":
            quote = None if c == "'" else quote
        elif quote == '"':
            if c == "\\":
                i += 1
            elif c == '"':
                quote = None
        elif c == "\\":
            if i + 1 >= n:
                return "a trailing backslash (the command continues on another line)"
            i += 1
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or cmd[i - 1] in " \t"):
            return None
        elif c == ";":
            return "';'"
        elif cmd[i:i + 2] in ("&&", "||"):
            return f"'{cmd[i:i + 2]}'"
        i += 1
    return None


def check_runbook(lines, infence):
    found = []
    if not any(TITLE_RE.match(ln) and not infence[i] for i, ln in enumerate(lines)):
        found.append((1, "R1", "missing '# ' title line"))
    heads = [(i, ln) for i, ln in enumerate(lines) if H2_RE.match(ln) and not infence[i]]
    sections = {}
    for n, (i, ln) in enumerate(heads):
        m = SECTION_RE.match(ln)
        if not m:
            continue
        name = m.group(1)
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        if name in sections:
            found.append((i + 1, "R2", f"## {name} appears more than once"))
            continue
        sections[name] = (i, end)
    for name in ("Steps", "Confirm"):
        if name not in sections:
            found.append((1, "R2", f"missing '## {name}' section"))
            continue
        start, end = sections[name]
        if not any(ln.strip() for ln in lines[start + 1:end]):
            found.append((start + 1, "R2", f"'## {name}' section is empty"))
    if "Steps" in sections:
        found += check_steps(lines, infence, *sections["Steps"])
    return found


def check_steps(lines, infence, start, end):
    found = []
    steps = []  # (index, number)
    for i in range(start + 1, end):
        m = STEP_RE.match(lines[i]) if not infence[i] else None
        if m:
            steps.append((i, int(m.group(1))))
    if not steps:
        if any(ln.strip() for ln in lines[start + 1:end]):
            found.append((start + 1, "R3", "'## Steps' holds no numbered item (1. 2. 3.)"))
        return found
    blocks = fence_map(lines)[1]
    prev = 0
    for k, (i, num) in enumerate(steps):
        if num != prev + 1:
            found.append((i + 1, "R3", f"step numbered {num}, expected {prev + 1}"))
        prev = num
        stop = steps[k + 1][0] if k + 1 < len(steps) else end
        mine = [b for b in blocks if i < b[0] < stop]
        if not mine:
            found.append((i + 1, "R4", f"step {num} has no fenced code block"))
            continue
        if len(mine) > 1:
            found.append((i + 1, "R4", f"step {num} has {len(mine)} code blocks; needs exactly one"))
            continue
        open_i, close_i = mine[0]
        if close_i is None:
            found.append((open_i + 1, "R4", f"step {num}: code fence is never closed"))
            continue
        cmds = [j for j in range(open_i + 1, close_i)
                if lines[j].strip() and not lines[j].strip().startswith("#")]
        if len(cmds) != 1:
            found.append((i + 1, "R4", f"step {num} has {len(cmds)} command lines; needs exactly one"))
            continue
        bad = chained_operator(lines[cmds[0]].strip())
        if bad:
            found.append((cmds[0] + 1, "R5", f"step {num} command has {bad}; one command per step"))
    return found


# ---------------------------------------------------------------- driver

def check_text(kind, text):
    """Return a sorted list of (line, rule, message). Empty list means valid."""
    lines, infence = prepare(text)
    if kind in ("entry", "changelog"):
        found = check_entries(kind, lines, infence)
    else:
        found = check_runbook(lines, infence)
    return sorted(found, key=lambda f: (f[0], f[1]))


def read_text(path):
    p = Path(path)
    if not p.exists():
        raise Usage(f"{path}: no such file")
    if p.is_dir():
        raise Usage(f"{path}: is a directory")
    if not p.is_file():
        raise Usage(f"{path}: not a regular file")
    try:
        data = p.read_bytes()
    except OSError as exc:
        raise Usage(f"{path}: cannot read ({exc.strerror})")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Usage(f"{path}: not valid UTF-8")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="chgcheck.py", description=(__doc__ or "").split("\n\n")[0],
        epilog="Exit 0 valid, 1 invalid, 2 usage or unreadable input.")
    parser.add_argument("--kind", required=True, choices=KINDS)
    parser.add_argument("paths", metavar="PATH", nargs="+")
    args = parser.parse_args(argv)
    try:
        texts = [(p, read_text(p)) for p in args.paths]
    except Usage as exc:
        print(f"chgcheck: {exc}", file=sys.stderr)
        return 2
    bad = False
    for path, text in texts:
        found = check_text(args.kind, text)
        if not found:
            print(f"PASS {path}")
            continue
        bad = True
        for line, rule, msg in found:
            print(f"FAIL {path}:{line}: {rule}: {msg}")
    print("RESULT: INVALID" if bad else "RESULT: OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
