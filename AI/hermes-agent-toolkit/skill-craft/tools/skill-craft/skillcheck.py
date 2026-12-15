#!/usr/bin/env python3
# skillcheck.py - a small read-only checker for the shape of a folder of skills.
# Standard library only (Python 3.10+). One file: copy it and run it.
#
#     python3 -I -B skillcheck.py [options] ROOT
#     python3 -I -B skillcheck.py --split ORIGINAL PART [PART ...]
#
# This is a proposal, not a definitive tool. It judges only the shape of a skill folder, never its
# meaning or quality. It opens files for reading and writes only to stdout and stderr; it never
# executes a skill's content, never edits, never reaches the network.
#
# OUTPUT. One line per finding on stdout: `path:line: ID: message` (line 0 when the finding is about
# a whole file). Paths are printed as ROOT joined with the path below it. A summary goes to stderr:
# `skillcheck: N skills, E errors, W warnings`. A clean run prints nothing on stdout.
# EXIT CODES. 0 no errors (warnings alone are exit 0); 1 at least one error; 2 usage error (missing
# ROOT, not a directory, a bad flag value, an unknown flag).
#
# WHAT IS A SKILL. Every file named SKILL.md at any depth below ROOT (and ROOT/SKILL.md itself).
# Directories named .git, .hub or .archive are skipped; symbolic links to directories are not
# followed. Files are decoded as UTF-8 with undecodable bytes replaced.
#
# FRONTMATTER PARSER (the exact subset).
#   * The file must start with a line `---` at byte zero (a byte-order mark, a leading blank line or
#     leading spaces make it absent) and the block closes at the first later line that is `---`
#     (trailing whitespace and a carriage return are ignored). The rest of the file is the body.
#   * Inside, only TOP-LEVEL `key: value` pairs are read. A key starts in column 0 and matches
#     [A-Za-z0-9_][A-Za-z0-9_.-]*, followed by `:` and then a space, a line end or nothing. Blank lines
#     and lines whose first character is `#` are skipped. Later duplicates of a key replace earlier ones.
#   * A value is one of: plain text (a trailing ` #comment` is removed); 'single quoted' ('' is an
#     apostrophe); "double quoted" (the escapes \\ \" \n \t \/ \uXXXX are decoded, any other backslash is
#     kept as written); or a block scalar introduced by `>` (folded) or `|` (literal), optionally
#     followed by a chop indicator `-` or `+` and/or an indent digit. A block runs over the following
#     lines that are indented by at least one space (or blank). Folded blocks join their lines with one
#     space (a blank line becomes a line break); literal blocks keep line breaks. For measuring, the
#     trailing line breaks of a block are always removed, whatever the chop indicator says.
#   * Lines indented with spaces after a plain or quoted value continue that value (joined by one
#     space). Lines indented under a key with an empty value are a nested structure and are skipped
#     (the key then has an empty value).
#   * UNPARSEABLE, reported as SK1: a tab anywhere in the leading whitespace of a frontmatter line; a
#     non-blank, non-comment top-level line that is not `key: value`; an indented line before any key;
#     a quoted value that is never closed or has text after its closing quote that is not a comment.
#   * Everything else (flow collections, anchors, tags, multi-document streams) is not understood: such
#     a value is kept as plain text, never evaluated.
#
# RULES. severity, default, detection. A rule marked [convention] is this page's own or one setup's
# convention; the rest follow the official minimum or limits that the documentation page quotes.
#   SK1 error, always. The frontmatter is present, closed and parseable; it has a non-empty `name`; a
#       non-empty `description`; and the body holds at least one non-whitespace character. One finding
#       per unmet element. After an unparseable or missing frontmatter the other rules skip that skill.
#   SK2 error, always. `name` is at most 64 characters and matches ^[a-z0-9]+(-[a-z0-9]+)*$ (lowercase
#       letters, digits and hyphens; no leading, trailing or doubled hyphen).
#   SK3 error, always. `name` equals the name of the folder that holds the SKILL.md (for ROOT/SKILL.md,
#       the name of ROOT as an absolute path).
#   SK4 error, always. No two skills share a `name` anywhere under ROOT, nested folders included. One
#       finding for the name, placed on the first path (in sorted order), listing every path.
#   SK5 error, always. `description` is at most 1024 characters (`--max-description N` changes the
#       ceiling; [convention] when set below the default). With `--description-prefix TEXT` the
#       description must also start with TEXT, case-sensitive ([convention]).
#   SK6 error, always [convention]. Every support file the body names exists. Named means: a token
#       matching (references|templates|scripts|assets)/[A-Za-z0-9_./-]+ (as a markdown link target, an
#       inline-code span or a bare word alike), not preceded by a letter, digit, `_`, `-` or `/` (a
#       leading `./` is allowed), outside fenced code blocks. A trailing `.`, `,` or `)` is trimmed;
#       a token that ends in `/` names a folder and is not checked; a token directly followed by `<`
#       or `*` is a placeholder and is skipped. A fence opens at a line that starts (after spaces)
#       with three or more backticks or tildes and closes at a line starting with the same character,
#       at least as many times; an unclosed fence runs to the end. The path is resolved against the
#       skill's folder and must exist (file or folder).
#   SK7 warning, always [convention]. A support folder (references, templates, scripts or assets,
#       directly inside the skill's folder) holds at least one file at any depth, yet its name does not
#       occur anywhere in the body (fenced code included) as a whole word. A prose use of the word
#       counts as a mention: this is a weak check.
#   SK8 warning, always. The body is longer than `--max-lines N` lines (default 500, the open
#       standard's guidance), or, only when set, has fewer than `--min-words` or more than
#       `--max-words` whitespace-separated words. Body lines are the lines after the closing `---`,
#       without the empty piece after a final line break. This is not the stock linter's 24,000-character
#       check, which stays the stock linter's business.
#   SK9 error, only with `--require-when-to-use` [convention]. The body holds an ATX heading (one to six
#       `#`, any level, outside fenced code) whose text, trailing `#` marks removed and case-folded, is
#       `when to use`. Setext (underlined) headings are not recognised.
# Skipped on purpose (the stock linter of Hermes owns them): incident-log-shaped bodies, many reference
# files, bodies past about 24,000 characters.
#
# SPLIT MODE (SP1), [convention]: `--split ORIGINAL PART [PART ...]` takes files, not folders. It proves
# only that no line vanished, not that the split is sensible. Take every line of ORIGINAL after its
# frontmatter block (frontmatter excluded: a split legitimately changes name and description lines; a
# file without a closed frontmatter block counts whole). Normalise each line: strip leading and trailing
# whitespace and collapse runs of whitespace to one space; ignore lines empty after that. Do the same for
# each PART. The check passes when every normalised original line appears at least once in the union of
# the parts' lines. Otherwise it prints, for each lost line,
# `ORIGINAL:line: SP1: line not found in any part: <first 80 characters>` (line = the line in the original
# file) and exits 1. Lines that the parts added are not judged.
#
# KNOWN LIMITS. Frontmatter is a subset of YAML (see above); a skill that relies on YAML features outside
# it is reported or read differently than a full YAML parser would. SK6 can miss paths written in other
# ways and can flag a path that the text means as an example. SK7 counts prose uses of a folder's name.
# HOW TO ADD A RULE. Write a function check_xxx(skill, flags, out) that appends (line, id, severity,
# message) tuples, call it from check_skill(), add one fixture folder and one test named for the rule id.

import argparse
import os
import re
import sys

DEFAULT_MAX_DESCRIPTION = 1024
DEFAULT_MAX_LINES = 500
SKIP_DIRS = {".git", ".hub", ".archive"}
SUPPORT_DIRS = ("references", "templates", "scripts", "assets")

KEY_RE = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_.-]*):(?:[ ]+(.*))?$")
BLOCK_RE = re.compile(r"^([>|])([+-]?)([1-9]?)([+-]?)(?:[ ]+#.*)?\s*$")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FENCE_RE = re.compile(r"^[ ]*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^[ ]{0,3}#{1,6}[ \t]+(.*?)[ \t]*$")
SUPPORT_RE = re.compile(r"(?<![A-Za-z0-9_\-/])(?:\./)?((?:references|templates|scripts|assets)/[A-Za-z0-9_./-]+)")


class UsageError(Exception):
    pass


class FrontmatterError(Exception):
    def __init__(self, line, message):
        super().__init__(message)
        self.line = line
        self.message = message


class Flags:
    def __init__(self, max_description=DEFAULT_MAX_DESCRIPTION, description_prefix=None, max_lines=DEFAULT_MAX_LINES,
                 min_words=None, max_words=None, require_when_to_use=False):
        self.max_description = max_description
        self.description_prefix = description_prefix
        self.max_lines = max_lines
        self.min_words = min_words
        self.max_words = max_words
        self.require_when_to_use = require_when_to_use


# ---------------------------------------------------------------- reading and parsing

def read_lines(path):
    with open(path, "rb") as f:
        data = f.read()
    text = data.decode("utf-8", "replace")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [l[:-1] if l.endswith("\r") else l for l in lines]


def split_frontmatter(lines):
    """Return the index of the closing `---` line (0-based), or None when no closed block starts the file."""
    if not lines or lines[0].rstrip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].rstrip() == "---":
            return i
    return None


def _strip_comment(value):
    m = re.search(r"\s#", value)
    return value[:m.start()].rstrip() if m else value.rstrip()


def _unquote_double(s):
    out, i = [], 0
    simple = {"\\": "\\", '"': '"', "n": "\n", "t": "\t", "/": "/"}
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            if n in simple:
                out.append(simple[n])
                i += 2
                continue
            if n == "u" and re.fullmatch(r"[0-9a-fA-F]{4}", s[i + 2:i + 6] or ""):
                out.append(chr(int(s[i + 2:i + 6], 16)))
                i += 6
                continue
        out.append(c)
        i += 1
    return "".join(out)


def _read_quoted(first, cont, lineno):
    """first: text starting with a quote char. cont: following indented lines. Returns (value, used_continuations)."""
    q = first[0]
    pieces, used = [first[1:]], 0
    while True:
        text = pieces[-1]
        end = _find_close(text, q)
        if end is not None:
            rest = text[end + 1:].strip()
            if rest and not rest.startswith("#"):
                raise FrontmatterError(lineno, "text after the closing quote")
            pieces[-1] = text[:end]
            body = " ".join(p.strip() if i else p.rstrip() for i, p in enumerate(pieces))
            body = body.strip() if len(pieces) > 1 else body
            value = body.replace("''", "'") if q == "'" else _unquote_double(body)
            return value, used
        if used >= len(cont):
            raise FrontmatterError(lineno, "quoted value is not closed")
        pieces.append(cont[used][1])
        used += 1


def _find_close(text, q):
    i = 0
    while i < len(text):
        c = text[i]
        if q == '"' and c == "\\":
            i += 2
            continue
        if c == q:
            if q == "'" and text[i + 1:i + 2] == "'":
                i += 2
                continue
            return i
        i += 1
    return None


def parse_frontmatter(fm_lines, first_lineno):
    """fm_lines: lines strictly between the fences. Returns {key: (value, lineno)}. Raises FrontmatterError."""
    entries = {}
    i, n = 0, len(fm_lines)
    seen_key = False
    while i < n:
        line, lineno = fm_lines[i], first_lineno + i
        lead = line[:len(line) - len(line.lstrip(" \t"))]
        if "\t" in lead:
            raise FrontmatterError(lineno, "tab in the indentation of the frontmatter")
        if not line.strip() or line.startswith("#"):
            i += 1
            continue
        if line[0] == " ":
            if not seen_key:
                raise FrontmatterError(lineno, "indented line before any key")
            i += 1
            continue
        m = KEY_RE.match(line.rstrip())
        if not m:
            raise FrontmatterError(lineno, "line is not a `key: value` pair")
        seen_key = True
        key, raw = m.group(1), (m.group(2) or "").strip()
        j = i + 1
        cont = []  # following lines indented with spaces (or blank): (lineno, text)
        while j < n and (fm_lines[j].startswith(" ") or not fm_lines[j].strip()):
            if "\t" in fm_lines[j][:len(fm_lines[j]) - len(fm_lines[j].lstrip(" \t"))]:
                raise FrontmatterError(first_lineno + j, "tab in the indentation of the frontmatter")
            cont.append((first_lineno + j, fm_lines[j]))
            j += 1
        while cont and not cont[-1][1].strip():
            cont.pop()  # trailing blank lines belong to nothing
            j -= 1
        block = BLOCK_RE.match(raw)
        if raw[:1] in ("'", '"'):
            value, used = _read_quoted(raw, [(ln, t.strip()) for ln, t in cont], lineno)
            entries[key] = (value, lineno)
            i = i + 1 + used
            continue
        if block:
            texts = [t for _, t in cont]
            indent = min((len(t) - len(t.lstrip(" ")) for t in texts if t.strip()), default=0)
            texts = [t[indent:].rstrip() if t.strip() else "" for t in texts]
            if block.group(1) == "|":
                value = "\n".join(texts)
            else:
                value = _fold(texts)
            entries[key] = (value.rstrip("\n"), lineno)
        elif raw:
            parts = [_strip_comment(raw)] + [t.strip() for _, t in cont if t.strip() and not t.strip().startswith("#")]
            entries[key] = (" ".join(p for p in parts if p), lineno)
        else:
            entries[key] = ("", lineno)
        i = j
    return entries


def _fold(texts):
    out, pending_break = [], 0
    for t in texts:
        if not t:
            pending_break += 1
            continue
        if out:
            out.append("\n" * pending_break if pending_break else " ")
        out.append(t)
        pending_break = 0
    return "".join(out)


# ---------------------------------------------------------------- one skill

class Skill:
    def __init__(self, path, folder):
        self.path = path          # the printed path
        self.folder = folder      # absolute folder holding SKILL.md
        self.name = None
        self.name_line = 1
        self.description = None
        self.desc_line = 1
        self.body = []
        self.body_start = 1       # 1-based line number of the first body line
        self.broken = False       # frontmatter absent, unclosed or unparseable


def load_skill(path, folder, findings):
    sk = Skill(path, folder)
    try:
        lines = read_lines(path)
    except OSError as exc:
        findings.append((path, 0, "SK1", "error", f"cannot read file: {exc.strerror}"))
        sk.broken = True
        return sk
    end = split_frontmatter(lines)
    if end is None:
        why = "frontmatter is not closed by a `---` line" if lines and lines[0].rstrip() == "---" else \
            "frontmatter is missing: the file must start with `---`"
        findings.append((path, 1, "SK1", "error", why))
        sk.broken = True
        return sk
    sk.body = lines[end + 1:]
    sk.body_start = end + 2
    try:
        entries = parse_frontmatter(lines[1:end], 2)
    except FrontmatterError as exc:
        findings.append((path, exc.line, "SK1", "error", "frontmatter cannot be parsed: " + exc.message))
        sk.broken = True
        return sk
    for key in ("name", "description"):
        value, line = entries.get(key, ("", 1))
        if not value.strip():
            findings.append((path, line if key in entries else 1, "SK1", "error",
                             f"frontmatter has no non-empty `{key}`"))
        else:
            setattr(sk, key, value.strip() if key == "name" else value)
            setattr(sk, "name_line" if key == "name" else "desc_line", line)
    if not any(l.strip() for l in sk.body):
        findings.append((path, 0, "SK1", "error", "the body is empty"))
    return sk


def fenced_lines(body, start):
    """Yield (lineno, line, in_fence) for each body line; fence marker lines count as in a fence."""
    fence = None
    for k, line in enumerate(body):
        m = FENCE_RE.match(line)
        if m:
            run = m.group(1)
            if fence is None:
                fence = run
            elif run[0] == fence[0] and len(run) >= len(fence):
                fence = None
            yield start + k, line, True
            continue
        yield start + k, line, fence is not None


def check_skill(sk, flags, findings):
    p = sk.path
    if sk.name is not None:
        if len(sk.name) > 64 or not NAME_RE.match(sk.name):
            findings.append((p, sk.name_line, "SK2", "error",
                             f"name {sk.name[:40]!r} must be at most 64 characters of lowercase letters, digits "
                             "and single hyphens, not starting or ending with a hyphen"))
        folder = os.path.basename(sk.folder)
        if sk.name != folder:
            findings.append((p, sk.name_line, "SK3", "error", f"name {sk.name[:40]!r} differs from its folder {folder!r}"))
    if sk.description is not None:
        if len(sk.description) > flags.max_description:
            findings.append((p, sk.desc_line, "SK5", "error",
                             f"description has {len(sk.description)} characters, more than {flags.max_description}"))
        pre = flags.description_prefix
        if pre is not None and not sk.description.startswith(pre):
            findings.append((p, sk.desc_line, "SK5", "error", f"description does not start with {pre!r}"))
    prose = [(n, l) for n, l, infence in fenced_lines(sk.body, sk.body_start) if not infence]
    reported = set()
    for n, line in prose:
        for m in SUPPORT_RE.finditer(line):
            token, nxt = m.group(1), line[m.end():m.end() + 1]
            if nxt in ("<", "*"):
                continue
            token = token.rstrip(".,)")
            if token.endswith("/") or token in reported or not token:
                continue
            reported.add(token)
            if not os.path.exists(os.path.join(sk.folder, token)):
                findings.append((p, n, "SK6", "error", f"names a support file that does not exist: {token}"))
    body_text = "\n".join(sk.body)
    for d in SUPPORT_DIRS:
        full = os.path.join(sk.folder, d)
        if os.path.isdir(full) and not os.path.islink(full) and any(files for _, _, files in os.walk(full)):
            if not re.search(r"(?<![A-Za-z0-9_-])" + d + r"(?![A-Za-z0-9_-])", body_text):
                findings.append((p, 0, "SK7", "warning", f"folder {d}/ holds files but its name is not in the body"))
    nlines = len(sk.body)
    if nlines > flags.max_lines:
        findings.append((p, 0, "SK8", "warning", f"body has {nlines} lines, more than {flags.max_lines}"))
    words = len(body_text.split())
    if flags.max_words is not None and words > flags.max_words:
        findings.append((p, 0, "SK8", "warning", f"body has {words} words, more than {flags.max_words}"))
    if flags.min_words is not None and words < flags.min_words:
        findings.append((p, 0, "SK8", "warning", f"body has {words} words, fewer than {flags.min_words}"))
    if flags.require_when_to_use:
        found = False
        for n, line in prose:
            m = HEADING_RE.match(line)
            if m and re.sub(r"[ \t]+#+$", "", m.group(1)).strip().casefold() == "when to use":
                found = True
                break
        if not found:
            findings.append((p, 0, "SK9", "error", "no heading `When to Use` in the body"))


# ---------------------------------------------------------------- the folder

def find_skills(root):
    found = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        if "SKILL.md" in files and os.path.isfile(os.path.join(d, "SKILL.md")):
            found.append(d)
    return found


def check_root(root, flags):
    findings, skills = [], []
    for d in find_skills(root):
        path = os.path.join(d, "SKILL.md")
        skills.append(load_skill(path, os.path.abspath(d), findings))
    for sk in skills:
        if not sk.broken:
            check_skill(sk, flags, findings)
    by_name = {}
    for sk in skills:
        if sk.name:
            by_name.setdefault(sk.name, []).append(sk)
    for name, group in sorted(by_name.items()):
        if len(group) > 1:
            group = sorted(group, key=lambda s: s.path)
            findings.append((group[0].path, group[0].name_line, "SK4", "error",
                             f"name {name[:40]!r} is used by {len(group)} skills: " + ", ".join(s.path for s in group)))
    return findings, len(skills)


# ---------------------------------------------------------------- split mode

def normalise(line):
    return " ".join(line.split())


def body_lines(path):
    """Return [(lineno, normalised line)] for non-empty lines after the frontmatter block."""
    lines = read_lines(path)
    end = split_frontmatter(lines)
    first = 0 if end is None else end + 1
    out = []
    for k in range(first, len(lines)):
        norm = normalise(lines[k])
        if norm:
            out.append((k + 1, norm))
    return out


def check_split(original, parts):
    kept = set()
    for part in parts:
        kept.update(text for _, text in body_lines(part))
    lost = [(n, t) for n, t in body_lines(original) if t not in kept]
    total = len(body_lines(original))
    return [(original, n, "SP1", "error", "line not found in any part: " + t[:80]) for n, t in lost], total


# ---------------------------------------------------------------- command line

def _int_at_least(minimum):
    def conv(text):
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(f"not a whole number: {text!r}")
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be at least {minimum}: {value}")
        return value
    return conv


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def build_parser():
    p = Parser(prog="skillcheck.py", add_help=True,
               description="Read-only checker for the shape of a folder of skills (rules SK1 to SK9) and a "
                           "line-loss check for a split (SP1). A proposal, not a definitive tool. "
                           "Output: path:line: ID: message. Exit 0 no errors, 1 errors, 2 usage error.",
               usage="skillcheck.py [options] ROOT\n       skillcheck.py --split ORIGINAL PART [PART ...]")
    p.add_argument("paths", nargs="*", metavar="PATH", help="ROOT, or with --split: ORIGINAL then one or more PART files")
    p.add_argument("--max-description", type=_int_at_least(1), default=DEFAULT_MAX_DESCRIPTION, metavar="N",
                   help="SK5: longest description allowed (default 1024; one setup's convention is 60)")
    p.add_argument("--description-prefix", metavar="TEXT", default=None,
                   help="SK5: also demand the description start with TEXT, case-sensitive (one setup's convention: 'Use when')")
    p.add_argument("--max-lines", type=_int_at_least(1), default=DEFAULT_MAX_LINES, metavar="N",
                   help="SK8: warn when the body has more than N lines (default 500)")
    p.add_argument("--min-words", type=_int_at_least(0), default=None, metavar="N",
                   help="SK8: warn when the body has fewer than N words (off by default)")
    p.add_argument("--max-words", type=_int_at_least(1), default=None, metavar="N",
                   help="SK8: warn when the body has more than N words (off by default)")
    p.add_argument("--require-when-to-use", action="store_true",
                   help="SK9: demand a heading 'When to Use' in every body (one setup's convention; off by default)")
    p.add_argument("--split", action="store_true",
                   help="SP1: check that no line of ORIGINAL vanished from the union of the PART files (frontmatter excluded)")
    p.add_argument("--quiet", action="store_true",
                   help="do not print warnings on stdout (they still count in the summary on stderr)")
    return p


def main(argv=None):
    out, err = sys.stdout, sys.stderr
    try:
        args = build_parser().parse_args(argv)
        if args.min_words is not None and args.max_words is not None and args.min_words > args.max_words:
            raise UsageError("--min-words is larger than --max-words")
        if args.split:
            if len(args.paths) < 2:
                raise UsageError("--split needs ORIGINAL and at least one PART")
            for f in args.paths:
                if not os.path.isfile(f):
                    raise UsageError(f"not a file: {f}")
        else:
            if len(args.paths) != 1:
                raise UsageError("expected exactly one ROOT folder" if args.paths else "missing ROOT folder")
            if not os.path.isdir(args.paths[0]):
                raise UsageError(f"not a directory: {args.paths[0]}")
    except UsageError as exc:
        print(f"skillcheck: {exc}", file=err)
        return 2
    if args.split:
        try:
            findings, total = check_split(args.paths[0], args.paths[1:])
        except OSError as exc:
            print(f"skillcheck: cannot read {exc.filename}: {exc.strerror}", file=err)
            return 2
        for path, line, rid, _sev, msg in findings:
            print(f"{path}:{line}: {rid}: {msg}", file=out)
        print(f"skillcheck: split: {total} lines checked, {len(findings)} lost", file=err)
        return 1 if findings else 0
    flags = Flags(args.max_description, args.description_prefix, args.max_lines, args.min_words, args.max_words,
                  args.require_when_to_use)
    findings, nskills = check_root(args.paths[0], flags)
    findings.sort(key=lambda f: (f[0], f[1], f[2], f[4]))
    errors = sum(1 for f in findings if f[3] == "error")
    warnings = len(findings) - errors
    for path, line, rid, sev, msg in findings:
        if sev == "warning" and args.quiet:
            continue
        print(f"{path}:{line}: {rid}: {msg}", file=out)
    print(f"skillcheck: {nskills} skills, {errors} errors, {warnings} warnings", file=err)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
