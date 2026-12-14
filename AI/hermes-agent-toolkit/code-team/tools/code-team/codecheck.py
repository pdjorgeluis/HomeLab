#!/usr/bin/env python3
"""codecheck.py - check the SHAPE of the four records a code team produces.

    python3 -I -B tools/code-team/codecheck.py [--as recon|build|verdict|gate] [--dir DIR] FILE...

The kind of a file comes from its name: ``-RECON.md`` (scout), ``-BUILD.md`` (builder handoff),
``-VERDICT.md`` (verifier), ``-GATE.md`` (orchestrator). ``--as`` forces the kind for every FILE
(the unfilled templates are named recon.md, build.md, verdict.md and gate.md). A file with no
suffix and no ``--as`` is a usage error. ``--dir DIR`` adds every file below DIR that carries one
of the four suffixes and cross-checks the chain: a VERDICT's ``Build:`` must name a BUILD file in
the set, a GATE's ``Verdict:`` a VERDICT file in the set.

This checks that fields and sections exist and agree with each other, and nothing more. It never
runs a command and cannot know that a quoted output line is real or that a claim is true: a
verdict that is well formed but false passes. A file that passes is well formed, not correct.

Output: ``OK path`` or one ``FAIL path: <rule id>: <message>`` line per broken rule, then
``RESULT: VALID`` or ``RESULT: INVALID``. A failure line names a line number and never prints file
content. Exit 0 all valid, 1 any invalid, 2 usage error or an unreadable file. Reads only; writes
nothing. Standard library only.

Rules (the ids are used in the docs, the fixtures and the test names)::

    R1 first line is "# RECON" and a title
    R2 a line "Question:" with a non-empty value
    R3 a line "Files changed: none"
    R4 headings (any level, any case) Findings, Commands run, Unknowns
    R5 Findings holds at least one item ("- " or numbered) and every item ends with a source in
       square brackets: a path:line, a command followed by "->", or a URL
    B1 first line is "# BUILD" and a title
    B2 lines "Slice:", "Builder:", "Branch:", "Worktree:", each non-empty
    B3 headings Tests, Commits, Not done
    B4 under Tests the lines "Red:", "Green:" and "Full suite:", each a command, "->" and a quoted result
    B5 under Commits at least one item with a 7 to 40 character hexadecimal id; a line "Pushed: no"
    B6 a line "Weakened tests: none"
    V1 first line is "# VERDICT" and a title
    V2 a line "Verdict:" that is exactly SHIP, FIX or ESCALATE
    V3 a line "Build:" naming a file that ends -BUILD.md, and a line "Verifier:" with a value
       (with --dir the named BUILD file must be in the set)
    V4 a Criteria heading whose items all have the form
       - C<n>: <criterion> | claim: <text> | evidence: <command> -> "<output line>"   (or evidence: none)
    V5 SHIP: no criterion has evidence none and no Findings item is tagged [blocker];
       FIX: a Findings heading holds at least one item tagged [blocker]
    V6 with the BUILD in the checked set, the Verifier differs from that BUILD's Builder
    G1 first line is "# GATE" and a title
    G2 a line "Decision:" that is exactly SHIP, FIX or ESCALATE
    G3 a line "Verdict:" naming a file that ends -VERDICT.md (with --dir it must be in the set)
    G4 a line "Fix round:" that is 0, 1 or 2
    G5 Decision FIX needs Fix round below 2 (at round 2 only SHIP or ESCALATE stand)
    G6 a Re-run heading with at least one item of the form <command> -> "<output line>"
    G7 with the VERDICT in the checked set, Decision SHIP needs "Verdict: SHIP" in it
    S1 no line shaped like a secret (private-key header, a long Bearer value, or password, token,
       secret or api_key followed by = or : and a literal value of 12 or more characters)
"""

import argparse
import os
import re
import sys

MAX_BYTES = 1 << 20
SUFFIX = {"recon": "-RECON.md", "build": "-BUILD.md", "verdict": "-VERDICT.md", "gate": "-GATE.md"}
WORDS = ("SHIP", "FIX", "ESCALATE")

FIELD = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+)?(?:\*\*|__)?([A-Za-z][A-Za-z -]*?)[ \t]*(?:\*\*|__)?[ \t]*:(?:\*\*|__)?[ \t]*(.*?)[ \t]*$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t#]*$")
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
LISTITEM = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+(\S.*)$")
PLACEHOLDER_ONLY = re.compile(r"^<[^<>]*>$")
DASHES = "\u2013\u2014-"
REF = {"build": re.compile(r"([^\s`'\"()<>\[\]]+-BUILD\.md)"),
       "verdict": re.compile(r"([^\s`'\"()<>\[\]]+-VERDICT\.md)")}
HEX_ID = re.compile(r"\b[0-9a-f]{7,40}\b")
SOURCE_TAIL = re.compile(r"\[([^\[\]]+)\][ \t]*[.;]?[ \t]*$")
SOURCE_OK = re.compile(r"\S+:\d+|->|https?://\S+")
CMD_RESULT = re.compile(r"^(.+?)[ \t]*->[ \t]*[\"\u201c](.+)[\"\u201d][ \t]*[.;]?$")
CRITERION = re.compile(r"^C\d+:[ \t]*(.+?)[ \t]\|[ \t]*claim:[ \t]*(.+?)[ \t]\|[ \t]*evidence:[ \t]*(.+?)[ \t]*$")
BLOCKER = re.compile(r"\[blocker\]", re.I)

SECRET_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")
SECRET_BEARER = re.compile(r"\bBearer[ \t]+(\S{16,})")
SECRET_WORD = re.compile(r"(?i)(?:password|token|secret|api[_-]?key)\w*[\"']?[ \t]*[:=][ \t]*[\"']?(\S{12,})")
SECRET_PLACEHOLDER = re.compile(r"^(?:\$\{?[A-Za-z_]\w*\}?|<[^<>\s][^<>]*>)[\"']?$")


class Doc:
    """A parsed record: lines, which of them sit in a code fence, fields and headings."""

    def __init__(self, text):
        self.lines = text.splitlines()
        self.fenced = []
        fence = None
        for line in self.lines:
            m = FENCE.match(line)
            if m:
                mark = m.group(1)
                if fence is None:
                    fence = mark
                elif mark[0] == fence[0] and len(mark) >= len(fence):
                    fence = None
                self.fenced.append(True)
                continue
            self.fenced.append(fence is not None)
        self.fields = {}
        self.headings = []          # (index, level, text)
        for i, line in enumerate(self.lines):
            if self.fenced[i]:
                continue
            h = HEADING.match(line)
            if h:
                if i > 0:           # line 1 is the record's title, not a section
                    self.headings.append((i, len(h.group(1)), h.group(2)))
                continue
            f = FIELD.match(line)
            if f:
                name = " ".join(f.group(1).lower().split())
                self.fields.setdefault(name, (i + 1, f.group(2)))

    def value(self, name):
        f = self.fields.get(name.lower())
        return f[1] if f else None

    def filled(self, name):
        """The value of a field when it is not empty and not a bare <placeholder>, else None."""
        v = self.value(name)
        return v if v and not PLACEHOLDER_ONLY.match(v.strip()) else None

    def find_heading(self, word):
        rx = re.compile(r"\b" + re.escape(_norm(word)) + r"\b")
        for h in self.headings:
            if rx.search(_norm(h[2])):
                return h
        return None

    def section(self, heading):
        """(line number, text) of the unfenced lines under `heading`, up to the next heading of
        the same or a higher level."""
        idx, level, _ = heading
        out = []
        for j in range(idx + 1, len(self.lines)):
            if self.fenced[j]:
                continue
            h = HEADING.match(self.lines[j])
            if h and len(h.group(1)) <= level:
                break
            out.append((j + 1, self.lines[j]))
        return out

    def items(self, heading):
        """(line number, text) of the list items in the section."""
        out = []
        for n, line in self.section(heading):
            m = LISTITEM.match(line)
            if m:
                out.append((n, m.group(1).strip()))
        return out


def _norm(s):
    return " ".join(s.lower().replace("-", " ").split())


def title_ok(first, word):
    return bool(re.match(r"^# " + word + r"\b[ \t:" + DASHES + r"]*([^\s:" + DASHES + r"].*)$", first.rstrip()))


def cmd_result(text):
    """True when text is `<command> -> "<result>"` with neither part a bare <placeholder>."""
    m = CMD_RESULT.match(text.strip())
    if not m:
        return False
    return not any(PLACEHOLDER_ONLY.match(g.strip().strip("`")) for g in m.groups())


def secret_findings(doc):
    out = []
    for n, line in enumerate(doc.lines, 1):
        hit = bool(SECRET_KEY.search(line))
        for m in SECRET_BEARER.finditer(line):
            if not SECRET_PLACEHOLDER.match(m.group(1)):
                hit = True
        for m in SECRET_WORD.finditer(line):
            if not SECRET_PLACEHOLDER.match(m.group(1)):
                hit = True
        if hit:
            out.append(("S1", f"line {n} has the shape of a secret; secrets never go in a record (use a $VARIABLE name)"))
    return out


def check_recon(doc):
    f = []
    if not title_ok(doc.lines[0] if doc.lines else "", "RECON"):
        f.append(("R1", "first line must be '# RECON' followed by a title"))
    if not doc.filled("question"):
        f.append(("R2", "needs a line 'Question:' with a value"))
    fc = doc.value("files changed")
    if fc is None or fc.strip().lower() != "none":
        f.append(("R3", "needs the line 'Files changed: none' (a scout changes nothing)"))
    for word in ("Findings", "Commands run", "Unknowns"):
        if not doc.find_heading(word):
            f.append(("R4", f"no heading containing '{word}'"))
    h = doc.find_heading("Findings")
    if h is not None:
        its = doc.items(h)
        if not its:
            f.append(("R5", "the Findings section holds no list item"))
        for n, text in its:
            m = SOURCE_TAIL.search(text)
            if not m or not SOURCE_OK.search(m.group(1)):
                f.append(("R5", f"line {n}: a finding must end with a source in [square brackets] "
                                "(a path:line, a command followed by ->, or a URL)"))
    return f + secret_findings(doc)


def check_build(doc):
    f = []
    if not title_ok(doc.lines[0] if doc.lines else "", "BUILD"):
        f.append(("B1", "first line must be '# BUILD' followed by a title"))
    for name in ("Slice", "Builder", "Branch", "Worktree"):
        if not doc.filled(name.lower()):
            f.append(("B2", f"needs a line '{name}:' with a value"))
    for word in ("Tests", "Commits", "Not done"):
        if not doc.find_heading(word):
            f.append(("B3", f"no heading containing '{word}'"))
    tests = doc.find_heading("Tests")
    if tests is not None:
        lines = doc.section(tests)
        for label in ("Red", "Green", "Full suite"):
            rx = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?(?:\*\*|__)?" + label + r"(?:\*\*|__)?[ \t]*:(?:\*\*|__)?[ \t]*(.*?)[ \t]*$", re.I)
            vals = [m.group(1) for _, t in lines for m in [rx.match(t)] if m]
            if not any(cmd_result(v) for v in vals):
                f.append(("B4", f"under Tests the line '{label}:' needs a command, '->' and a quoted result"))
    commits = doc.find_heading("Commits")
    if commits is not None and not any(HEX_ID.search(t) for _, t in doc.items(commits)):
        f.append(("B5", "the Commits section needs an item holding a 7 to 40 character hexadecimal commit id"))
    pushed = doc.value("pushed")
    if pushed is None or pushed.strip().lower() != "no":
        f.append(("B5", "needs the line 'Pushed: no' (a builder never pushes)"))
    wt = doc.value("weakened tests")
    if wt is None or wt.strip().lower() != "none":
        f.append(("B6", "needs the line 'Weakened tests: none'"))
    return f + secret_findings(doc)


def criteria(doc):
    """[(line number, parsed groups or None)] for each item under the Criteria heading."""
    h = doc.find_heading("Criteria")
    if h is None:
        return None
    return [(n, CRITERION.match(t)) for n, t in doc.items(h)]


def check_verdict(doc):
    f = []
    if not title_ok(doc.lines[0] if doc.lines else "", "VERDICT"):
        f.append(("V1", "first line must be '# VERDICT' followed by a title"))
    word = (doc.value("verdict") or "").strip()
    if word not in WORDS:
        f.append(("V2", "needs a line 'Verdict:' that is exactly SHIP, FIX or ESCALATE (upper case)"))
    if not REF["build"].search(doc.value("build") or ""):
        f.append(("V3", "needs a line 'Build:' naming a file that ends -BUILD.md"))
    if not doc.filled("verifier"):
        f.append(("V3", "needs a line 'Verifier:' with a value"))
    crit = criteria(doc)
    if crit is None:
        f.append(("V4", "no heading containing 'Criteria'"))
        crit = []
    elif not crit:
        f.append(("V4", "the Criteria section holds no list item"))
    for n, m in crit:
        if not m or not _evidence_ok(m.group(3)):
            f.append(("V4", f"line {n}: a criterion has the form "
                            "'- C<n>: <criterion> | claim: <text> | evidence: <command> -> \"<output line>\"' (or evidence: none)"))
    fh = doc.find_heading("Findings")
    blockers = [n for n, t in (doc.items(fh) if fh else []) if BLOCKER.search(t)]
    if word == "SHIP":
        if any(m and m.group(3).strip().lower().rstrip(".") == "none" for _, m in crit):
            f.append(("V5", "a SHIP verdict cannot hold a criterion whose evidence is none"))
        if blockers:
            f.append(("V5", f"a SHIP verdict cannot hold a finding tagged [blocker] (line {blockers[0]})"))
    elif word == "FIX" and not blockers:
        f.append(("V5", "a FIX verdict needs a Findings heading with at least one item tagged [blocker]"))
    return f + secret_findings(doc)


def _evidence_ok(text):
    t = text.strip()
    return t.lower().rstrip(".") == "none" or cmd_result(t)


def check_gate(doc):
    f = []
    if not title_ok(doc.lines[0] if doc.lines else "", "GATE"):
        f.append(("G1", "first line must be '# GATE' followed by a title"))
    word = (doc.value("decision") or "").strip()
    if word not in WORDS:
        f.append(("G2", "needs a line 'Decision:' that is exactly SHIP, FIX or ESCALATE (upper case)"))
    if not REF["verdict"].search(doc.value("verdict") or ""):
        f.append(("G3", "needs a line 'Verdict:' naming a file that ends -VERDICT.md"))
    rnd = (doc.value("fix round") or "").strip()
    if rnd not in ("0", "1", "2"):
        f.append(("G4", "needs a line 'Fix round:' that is 0, 1 or 2 (the fix rounds already used)"))
    elif word == "FIX" and rnd == "2":
        f.append(("G5", "Decision FIX at Fix round 2: after two fix rounds the decision is SHIP or ESCALATE"))
    h = doc.find_heading("Re-run")
    if h is None or not any(cmd_result(t) for _, t in doc.items(h)):
        f.append(("G6", "needs a Re-run heading with an item '<command> -> \"<output line>\"'"))
    return f + secret_findings(doc)


CHECKS = {"recon": check_recon, "build": check_build, "verdict": check_verdict, "gate": check_gate}


def find_ref(path, ref, candidates, root):
    """The checked file `ref` names, or None. Order: relative to the naming file's folder,
    relative to --dir, then a unique match by file name."""
    by_path = {os.path.normpath(p): p for p in candidates}
    for base in (os.path.dirname(path), root):
        if base is not None:
            cand = os.path.normpath(os.path.join(base, ref))
            if cand in by_path:
                return by_path[cand]
    same = [p for p in candidates if os.path.basename(p) == os.path.basename(ref)]
    return same[0] if len(same) == 1 else None


def chain_check(kind, path, doc, docs, kinds, root):
    """Cross-file rules for one record; `root` is the --dir folder or None."""
    f = []
    if kind == "verdict":
        m = REF["build"].search(doc.value("build") or "")
        if not m:
            return f
        builds = [p for p in docs if kinds[p] == "build"]
        target = find_ref(path, m.group(1), builds, root)
        if target is None:
            if root is not None:
                f.append(("V3", f"Build: names {os.path.basename(m.group(1))}, which is not in the checked set"))
            return f
        mine = (doc.value("verifier") or "").strip().lower()
        theirs = (docs[target].value("builder") or "").strip().lower()
        if mine and theirs and mine == theirs:
            f.append(("V6", f"the Verifier is the same as the Builder in {os.path.basename(target)}; the verifier must be independent"))
    elif kind == "gate":
        m = REF["verdict"].search(doc.value("verdict") or "")
        if not m:
            return f
        verdicts = [p for p in docs if kinds[p] == "verdict"]
        target = find_ref(path, m.group(1), verdicts, root)
        if target is None:
            if root is not None:
                f.append(("G3", f"Verdict: names {os.path.basename(m.group(1))}, which is not in the checked set"))
            return f
        if (doc.value("decision") or "").strip() == "SHIP" and (docs[target].value("verdict") or "").strip() != "SHIP":
            f.append(("G7", f"Decision SHIP but {os.path.basename(target)} is not a SHIP verdict"))
    return f


def kind_of(path, forced):
    if forced:
        return forced
    for kind, suf in SUFFIX.items():
        if os.path.basename(path).endswith(suf):
            return kind
    return None


def read_doc(path):
    if os.path.getsize(path) > MAX_BYTES:
        raise OSError("file is larger than 1 MiB")
    with open(path, "rb") as fh:
        return Doc(fh.read().decode("utf-8-sig"))


def collect(directory):
    out = []
    for d, dirs, names in os.walk(directory):
        dirs[:] = sorted(x for x in dirs if not x.startswith("."))
        for n in sorted(names):
            if any(n.endswith(s) for s in SUFFIX.values()):
                out.append(os.path.join(d, n))
    return out


def run(files, forced, directory, out=print, err=None):
    err = err or (lambda m: print(m, file=sys.stderr))
    kinds = {}
    for p in files:
        k = kind_of(p, forced)
        if k is None:
            err(f"codecheck: {p}: not named -RECON.md, -BUILD.md, -VERDICT.md or -GATE.md; use --as recon|build|verdict|gate")
            return 2
        kinds[p] = k
    if directory is not None:
        if not os.path.isdir(directory):
            err(f"codecheck: {directory}: not a directory")
            return 2
        found = [p for p in collect(directory) if p not in kinds]
        if not found and not files:
            err(f"codecheck: {directory}: no *-RECON.md, *-BUILD.md, *-VERDICT.md or *-GATE.md file below it")
            return 2
        for p in found:
            kinds[p] = kind_of(p, None)
    docs, bad = {}, False
    for p in kinds:
        try:
            docs[p] = read_doc(p)
        except (OSError, UnicodeDecodeError) as exc:
            err(f"codecheck: {p}: cannot read ({getattr(exc, 'strerror', None) or exc})")
            bad = True
    if bad:
        return 2
    invalid = False
    for p, k in kinds.items():
        found = CHECKS[k](docs[p]) + chain_check(k, p, docs[p], docs, kinds, directory)
        if found:
            invalid = True
            for rule, msg in found:
                out(f"FAIL {p}: {rule}: {msg}")
        else:
            out(f"OK {p}")
    out("RESULT: INVALID" if invalid else "RESULT: VALID")
    return 1 if invalid else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="codecheck.py", description="Check the shape of recon, build, verdict and gate records (shape only; runs nothing).")
    ap.add_argument("--as", dest="forced", choices=tuple(SUFFIX), help="treat every FILE as this kind")
    ap.add_argument("--dir", metavar="DIR", help="also check every record below DIR and cross-check the chain")
    ap.add_argument("files", nargs="*", metavar="FILE")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code in (0, None) else 2
    if not args.files and not args.dir:
        print("codecheck: give at least one FILE or --dir DIR", file=sys.stderr)
        return 2
    return run(args.files, args.forced, args.dir)


if __name__ == "__main__":
    sys.exit(main())
