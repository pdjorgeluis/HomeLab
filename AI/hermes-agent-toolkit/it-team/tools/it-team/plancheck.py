#!/usr/bin/env python3
"""plancheck.py - check the SHAPE of plan and apply records.

    python3 -I -B tools/it-team/plancheck.py [--as plan|apply] [--dir DIR] FILE...

The kind of a file comes from its name: ``...-PLAN.md`` is a plan, ``...-APPLY.md`` an apply
record. ``--as`` forces the kind for every FILE (the unfilled templates are named plan.md and
apply.md). A file with neither suffix and no ``--as`` is a usage error. ``--dir DIR`` adds every
``*-PLAN.md`` and ``*-APPLY.md`` below DIR.

This checks that fields and sections exist and agree with each other, and nothing more. It never
runs a command, never judges whether a command is right, never contacts a product and cannot prove
that a backout works. A file that passes is well formed, not safe.

Output: ``OK path`` or one ``FAIL path: <rule id>: <message>`` line per broken rule, then
``RESULT: VALID`` or ``RESULT: INVALID``. A failure line names a line number and never prints file
content. Exit 0 all valid, 1 any invalid, 2 usage error or an unreadable file. Reads only; writes
nothing. Standard library only.

Rules (the ids are used in the docs, the fixtures and the test names)::

    P1 first line is "# PLAN" and a title
    P2 a line "Tier:" with exactly T1, T2 or T3
    P3 headings (any level, any case) containing Objective, Restore point, Blast radius,
       Backout, Verification, Steps
    P4 the Steps section holds at least one numbered item
    P5 a line "Management path:" yes|no; if yes, tier T3 or a non-empty "Console access:" line
    P6 a line "Management-path pair:" yes|no; if yes, tier T2 or T3 and a Reviews heading with
       at least four numbered items
    P7 tier T2 and T3: a line "Approval:" that is "pending" or "granted by <name> <YYYY-MM-DD>"
    P8 a line "Executor:" with a value; for tier T3 the value is "human"
    P9 a line "Window:" with a value
    A1 first line is "# APPLY"
    A2 a line "Plan:" naming a file that ends -PLAN.md
    A3 lines "Tier:" and "Executed by:"; against a plan in the same checked set the tiers match,
       and tier T3 needs "Executed by: human"
    A4 headings Executed, Post-state, Live re-check, Deviations
    A5 under Executed at least one list item holding the word "result" or "->"
    A6 a line "Restore point:" with a value
    S1 no line shaped like a secret (private-key header, a long Bearer value, or password, token,
       secret or api_key followed by = or : and a literal value of 12 or more characters)
"""

import argparse
import datetime
import os
import re
import sys

MAX_BYTES = 1 << 20
SUFFIX = {"plan": "-PLAN.md", "apply": "-APPLY.md"}

FIELD = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+)?(?:\*\*|__)?([A-Za-z][A-Za-z -]*?)[ \t]*(?:\*\*|__)?[ \t]*:(?:\*\*|__)?[ \t]*(.*?)[ \t]*$")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t#]*$")
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
NUMBERED = re.compile(r"^[ \t]*\d+[.)][ \t]+\S")
LISTITEM = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+(\S.*)$")
PLAN_TITLE = re.compile(r"^# PLAN\b[ \t:\u2013\u2014-]*([^\s:\u2013\u2014-].*)$")
PLAN_REF = re.compile(r"([^\s`'\"()<>\[\]]+-PLAN\.md)")
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")

SECRET_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")
SECRET_BEARER = re.compile(r"\bBearer[ \t]+(\S{16,})")
SECRET_WORD = re.compile(r"(?i)(?:password|token|secret|api[_-]?key)\w*[\"']?[ \t]*[:=][ \t]*[\"']?(\S{12,})")
PLACEHOLDER = re.compile(r"^(?:\$\{?[A-Za-z_]\w*\}?|<[^<>\s][^<>]*>)[\"']?$")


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

    def field(self, name):
        """(line number, value) of the first line of that field, or None."""
        return self.fields.get(name.lower())

    def value(self, name):
        f = self.field(name)
        return f[1] if f else None

    def has_heading(self, word, exclude=()):
        return self.find_heading(word, exclude) is not None

    def find_heading(self, word, exclude=()):
        w = _norm(word)
        for h in self.headings:
            t = _norm(h[2])
            if w in t and not any(_norm(x) in t for x in exclude):
                return h
        return None

    def items(self, heading, pattern):
        """Lines of the section under `heading` (up to the next heading of the same or a higher
        level) that match `pattern`, outside code fences."""
        idx, level, _ = heading
        out = []
        for j in range(idx + 1, len(self.lines)):
            if not self.fenced[j]:
                h = HEADING.match(self.lines[j])
                if h and len(h.group(1)) <= level:
                    break
            if self.fenced[j]:
                continue
            m = pattern.match(self.lines[j])
            if m:
                out.append(m)
        return out


def _norm(s):
    return " ".join(s.lower().replace("-", " ").split())


def tier_of(doc):
    v = doc.value("tier")
    v = v.strip().upper() if v else ""
    return v if v in ("T1", "T2", "T3") else None


def valid_approval(value):
    """'pending', or 'granted by <name> <YYYY-MM-DD>' with a real calendar date."""
    v = value.strip()
    if re.match(r"(?i)pending\b", v):
        return True
    m = re.match(r"(?i)granted by\s+(.*)$", v)
    if not m:
        return False
    rest = m.group(1)
    d = DATE.search(rest)
    if not d:
        return False
    name = rest[:d.start()].strip(" \t,;:-()")
    if not re.search(r"[^\W\d_]", name):
        return False
    try:
        datetime.date.fromisoformat(d.group(1))
    except ValueError:
        return False
    return True


def secret_findings(doc):
    out = []
    for n, line in enumerate(doc.lines, 1):
        hit = bool(SECRET_KEY.search(line))
        for m in SECRET_BEARER.finditer(line):
            if not PLACEHOLDER.match(m.group(1)):
                hit = True
        for m in SECRET_WORD.finditer(line):
            if not PLACEHOLDER.match(m.group(1)):
                hit = True
        if hit:
            out.append(("S1", f"line {n} has the shape of a secret; secrets never go in a record (use a $VARIABLE name)"))
    return out


def check_plan(doc):
    f = []
    first = doc.lines[0] if doc.lines else ""
    if not PLAN_TITLE.match(first.rstrip()):
        f.append(("P1", "first line must be '# PLAN' followed by a title"))
    tier = tier_of(doc)
    if tier is None:
        f.append(("P2", "needs a line 'Tier:' whose whole value is T1, T2 or T3"))
    for word in ("Objective", "Restore point", "Blast radius", "Backout", "Verification"):
        if not doc.has_heading(word):
            f.append(("P3", f"no heading containing '{word}'"))
    steps = doc.find_heading("Steps", exclude=("Backout",))
    if steps is None:
        f.append(("P3", "no heading containing 'Steps'"))
    elif not doc.items(steps, NUMBERED):
        f.append(("P4", "the Steps section holds no numbered item"))
    mp = doc.value("management path")
    if mp is None or mp.strip().lower() not in ("yes", "no"):
        f.append(("P5", "needs a line 'Management path:' with yes or no"))
    elif mp.strip().lower() == "yes" and tier != "T3" and not (doc.value("console access") or "").strip():
        f.append(("P5", "management path is yes: the tier must be T3 or a line 'Console access:' needs a value"))
    pair = doc.value("management-path pair")
    if pair is None or pair.strip().lower() not in ("yes", "no"):
        f.append(("P6", "needs a line 'Management-path pair:' with yes or no"))
    elif pair.strip().lower() == "yes":
        if tier not in ("T2", "T3"):
            f.append(("P6", "management-path pair is yes: the tier must be T2 or T3"))
        reviews = doc.find_heading("Reviews")
        if reviews is None or len(doc.items(reviews, NUMBERED)) < 4:
            f.append(("P6", "management-path pair is yes: a Reviews heading needs at least four numbered items"))
    if tier in ("T2", "T3"):
        ap = doc.value("approval")
        if ap is None or not valid_approval(ap):
            f.append(("P7", f"tier {tier} needs a line 'Approval:' that is 'pending' or 'granted by <name> <YYYY-MM-DD>'"))
    ex = doc.value("executor")
    if ex is None or not ex.strip():
        f.append(("P8", "needs a line 'Executor:' with a value"))
    elif tier == "T3" and ex.strip().lower() != "human":
        f.append(("P8", "tier T3: the executor must be 'human'"))
    if not (doc.value("window") or "").strip():
        f.append(("P9", "needs a line 'Window:' with a value"))
    return f + secret_findings(doc)


def check_apply(doc):
    f = []
    first = doc.lines[0] if doc.lines else ""
    if not re.match(r"^# APPLY\b", first):
        f.append(("A1", "first line must be '# APPLY'"))
    if not PLAN_REF.search(doc.value("plan") or ""):
        f.append(("A2", "needs a line 'Plan:' naming a file that ends -PLAN.md"))
    tier = tier_of(doc)
    by = (doc.value("executed by") or "").strip()
    if tier is None:
        f.append(("A3", "needs a line 'Tier:' whose whole value is T1, T2 or T3"))
    if not by:
        f.append(("A3", "needs a line 'Executed by:' with a value"))
    elif tier == "T3" and by.lower() != "human":
        f.append(("A3", "tier T3: 'Executed by:' must be 'human'"))
    for word, label in (("Executed", "Executed"), ("Post-state", "Post-state"),
                        ("Live re-check", "Live re-check"), ("Deviations", "Deviations")):
        if not doc.has_heading(word):
            f.append(("A4", f"no heading containing '{label}'"))
    ex = doc.find_heading("Executed")
    if ex is not None:
        ok = any(re.search(r"\bresult\b|->", m.group(1), re.I) for m in doc.items(ex, LISTITEM))
        if not ok:
            f.append(("A5", "the Executed section needs a list item holding the word 'result' or '->'"))
    if not (doc.value("restore point") or "").strip():
        f.append(("A6", "needs a line 'Restore point:' with a value"))
    return f + secret_findings(doc)


def cross_check(apply_doc, plan_doc, plan_name):
    f = []
    pt, at = tier_of(plan_doc), tier_of(apply_doc)
    if pt and at and pt != at:
        f.append(("A3", f"tier {at} here but {plan_name} says {pt}"))
    by = (apply_doc.value("executed by") or "").strip()
    if pt == "T3" and by.lower() != "human" and by:
        f.append(("A3", f"{plan_name} is tier T3: 'Executed by:' must be 'human'"))
    return f


def find_plan(apply_path, ref, plans, root):
    """The checked plan an APPLY names, or None. Order: relative to the apply file's folder,
    relative to --dir, then a unique match by file name."""
    by_path = {os.path.normpath(p): p for p in plans}
    for base in (os.path.dirname(apply_path), root):
        if base is not None:
            cand = os.path.normpath(os.path.join(base, ref))
            if cand in by_path:
                return by_path[cand]
    same = [p for p in plans if os.path.basename(p) == os.path.basename(ref)]
    return same[0] if len(same) == 1 else None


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
            if n.endswith(SUFFIX["plan"]) or n.endswith(SUFFIX["apply"]):
                out.append(os.path.join(d, n))
    return out


def run(files, forced, directory, out=print, err=None):
    err = err or (lambda m: print(m, file=sys.stderr))
    items = []                                   # (path, kind)
    for p in files:
        k = kind_of(p, forced)
        if k is None:
            err(f"plancheck: {p}: not named -PLAN.md or -APPLY.md; use --as plan or --as apply")
            return 2
        items.append((p, k))
    if directory is not None:
        if not os.path.isdir(directory):
            err(f"plancheck: {directory}: not a directory")
            return 2
        found = [p for p in collect(directory) if p not in {i[0] for i in items}]
        if not found and not files:
            err(f"plancheck: {directory}: no *-PLAN.md or *-APPLY.md file below it")
            return 2
        items += [(p, kind_of(p, None)) for p in found]
    docs, bad = {}, False
    for p, _ in items:
        try:
            docs[p] = read_doc(p)
        except (OSError, UnicodeDecodeError) as exc:
            err(f"plancheck: {p}: cannot read ({getattr(exc, 'strerror', None) or exc})")
            bad = True
    if bad:
        return 2
    plans = [p for p, k in items if k == "plan"]
    invalid = False
    for p, k in items:
        found = check_plan(docs[p]) if k == "plan" else check_apply(docs[p])
        if k == "apply":
            m = PLAN_REF.search(docs[p].value("plan") or "")
            target = find_plan(p, m.group(1), plans, directory) if m else None
            if target is not None:
                found = found + cross_check(docs[p], docs[target], os.path.basename(target))
        if found:
            invalid = True
            for rule, msg in found:
                out(f"FAIL {p}: {rule}: {msg}")
        else:
            out(f"OK {p}")
    out("RESULT: INVALID" if invalid else "RESULT: VALID")
    return 1 if invalid else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="plancheck.py", description="Check the shape of plan and apply records (shape only; runs nothing).")
    ap.add_argument("--as", dest="forced", choices=("plan", "apply"), help="treat every FILE as this kind")
    ap.add_argument("--dir", metavar="DIR", help="also check every *-PLAN.md and *-APPLY.md below DIR")
    ap.add_argument("files", nargs="*", metavar="FILE")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code in (0, None) else 2
    if not args.files and not args.dir:
        print("plancheck: give at least one FILE or --dir DIR", file=sys.stderr)
        return 2
    return run(args.files, args.forced, args.dir)


if __name__ == "__main__":
    sys.exit(main())
