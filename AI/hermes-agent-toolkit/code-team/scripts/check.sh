#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
# It validates whatever skills and documents exist now and passes when none exist yet.
# CODE_TEAM_STRICT=1 also requires the complete set (README, ten documents, nine skills, the templates and charters).
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
tools="tools/code-team"
cc="$tools/codecheck.py"
fx="$tools/tests/fixtures"
t="$(mktemp -d)"
trap 'rm -rf "$t"' EXIT

step "1 unittest (checker rules, command line, templates, example, installer, scanner, this script)"
if [ -n "${CODE_TEAM_NESTED:-}" ]; then
  echo "skipped: this run is started by a test of check.sh itself"
else
  for d in tools/code-team/tests tests; do
    out=$(python3 -I -B -m unittest discover -s "$d" -t . 2>&1); rc=$?
    printf '%s\n' "$out" | tail -3
    [ $rc -eq 0 ] || bad "unittest $d"
  done
fi

step "2 the invented example passes (RESULT: VALID, exit 0), alone and as a chain"
python3 -I -B "$cc" "$tools"/example/*-RECON.md "$tools"/example/*-BUILD.md "$tools"/example/*-VERDICT.md "$tools"/example/*-GATE.md > "$t/ex.txt"; rc=$?
tail -1 "$t/ex.txt"
[ $rc -eq 0 ] || bad "example exit code $rc, expected 0"
tail -1 "$t/ex.txt" | grep -qx 'RESULT: VALID' || bad "example is not RESULT: VALID"
python3 -I -B "$cc" --dir "$tools/example" > "$t/exd.txt"; rc=$?
[ $rc -eq 0 ] || bad "example chain (--dir) exit code $rc, expected 0"

step "3 good fixtures pass (also the well-formed but false verdict); the unfilled templates are rejected; usage and unreadable files exit 2"
python3 -I -B "$cc" "$fx"/good/*-RECON.md "$fx"/good/*-BUILD.md "$fx"/good/*-VERDICT.md "$fx"/good/*-GATE.md > "$t/good.txt"; rc=$?
tail -1 "$t/good.txt"
[ $rc -eq 0 ] || bad "good fixtures exit code $rc, expected 0"
python3 -I -B "$cc" "$fx/good/F1-false-claim-VERDICT.md" >/dev/null; rc=$?
[ $rc -eq 0 ] || bad "the well-formed but false verdict: expected exit 0 (shape, not truth), got $rc"
for k in recon build verdict gate; do
  python3 -I -B "$cc" --as "$k" "$tools/templates/$k.md" > "$t/tpl.txt"; rc=$?
  [ $rc -eq 1 ] && grep -q '^FAIL' "$t/tpl.txt" || bad "$k template: expected FAIL and exit 1, got exit $rc"
  python3 -I -B "$cc" "$tools/templates/$k.md" >/dev/null 2>&1; rc=$?
  [ $rc -eq 2 ] || bad "$k template without --as: expected exit 2, got $rc"
done
python3 -I -B "$cc" /nonexistent-VERDICT.md >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "missing file: expected exit 2, got $rc"
python3 -I -B "$cc" >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "no arguments: expected exit 2, got $rc"
echo "templates rejected (exit 1), no-suffix and missing file exit 2"

step "4 every bad fixture exits 1 and prints its own rule id (and no other)"
for id in R1 R2 R3 R4 R5 B1 B2 B3 B4 B5 B6 V1 V2 V3 V4 V5 G1 G2 G3 G4 G5 G6 S1; do
  n=$(ls "$fx"/bad/"$id"-*.md 2>/dev/null | wc -l)
  [ "$n" -ge 1 ] || bad "no bad fixture for rule $id"
done
for id in V6 G7; do
  n=$(ls -d "$fx"/bad-pairs/"$id"-*/ 2>/dev/null | wc -l)
  [ "$n" -ge 1 ] || bad "no bad pair for rule $id"
done
for f in "$fx"/bad/*-RECON.md "$fx"/bad/*-BUILD.md "$fx"/bad/*-VERDICT.md "$fx"/bad/*-GATE.md; do
  id=$(basename "$f"); id=${id%%-*}
  out=$(python3 -I -B "$cc" "$f"); rc=$?
  others=$(printf '%s\n' "$out" | sed -n 's/^FAIL [^:]*: \([A-Z][0-9]*\): .*/\1/p' | sort -u | grep -vx "$id" || true)
  if [ $rc -eq 1 ] && printf '%s\n' "$out" | grep -q "^FAIL .*: $id: " && [ -z "$others" ]; then
    echo "ok   $(basename "$f") -> $id"
  else
    bad "$(basename "$f"): expected exit 1 and only $id, got exit $rc ($(printf '%s' "$out" | tr '\n' ' '))"
  fi
done
for d in "$fx"/bad-pairs/*/; do
  id=$(basename "$d"); id=${id%%-*}
  out=$(python3 -I -B "$cc" --dir "$d"); rc=$?
  others=$(printf '%s\n' "$out" | sed -n 's/^FAIL [^:]*: \([A-Z][0-9]*\): .*/\1/p' | sort -u | grep -vx "$id" || true)
  if [ $rc -eq 1 ] && printf '%s\n' "$out" | grep -q "^FAIL .*: $id: " && [ -z "$others" ]; then
    echo "ok   $(basename "$d")/ -> $id"
  else
    bad "$(basename "$d"): expected exit 1 and only $id, got exit $rc"
  fi
done
grep -q '^Decision: FIX' "$fx/bad/G5-fix-at-2-GATE.md" && grep -q '^Fix round: 2' "$fx/bad/G5-fix-at-2-GATE.md" \
  && python3 -I -B "$cc" "$fx/bad/G5-fix-at-2-GATE.md" | grep -q ': G5:' \
  && echo "ok   a gate with Decision: FIX at Fix round: 2 prints G5" || bad "G5 fixture is not Decision: FIX at Fix round: 2"

step "5 stdlib-only imports; syntax valid for Python 3.10"
python3 -I -B - <<'PY' || bad "non-stdlib import or syntax newer than 3.10"
import ast, pathlib, sys
local = {"tools", "tests"}
bad = set()
for top in ("tools", "scripts", "tests", "install.py"):
    p = pathlib.Path(top)
    files = [p] if p.is_file() else sorted(p.rglob("*.py"))
    for f in files:
        src = f.read_text(encoding="utf-8")
        try:
            tree = ast.parse(src, feature_version=(3, 10))
        except SyntaxError as exc:
            bad.add(f"{f}: not valid for 3.10 ({exc.msg})")
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module]
            for n in names:
                root = n.split(".")[0]
                if root not in sys.stdlib_module_names and root not in local:
                    bad.add(f"{f}: {n}")
print("imports: " + ("problems: " + ", ".join(sorted(bad)) if bad else "stdlib only; parses as Python 3.10"))
sys.exit(1 if bad else 0)
PY

step "6 skills present now: frontmatter name equals folder; description at most 60 characters, starts 'Use when'"
python3 -I -B - <<'PY' || bad "skill frontmatter"
import os, pathlib, re, sys
strict = os.environ.get("CODE_TEAM_STRICT") == "1"
files = sorted(pathlib.Path("tools/code-team/skills").glob("*/SKILL.md"))
problems = []
for f in files:
    text = f.read_text(encoding="utf-8")
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not m:
        problems.append(f"{f}: no YAML frontmatter between --- lines")
        continue
    fm = {}
    for line in m.group(1).split("\n"):
        k = re.match(r"^([A-Za-z_-]+):[ \t]*(.*)$", line)
        if k:
            fm[k.group(1)] = k.group(2).strip()
    name = fm.get("name", "").strip("\"'")
    raw = fm.get("description", "")
    desc = raw.strip("\"'")
    if name != f.parent.name:
        problems.append(f"{f}: name '{name}' is not the folder name '{f.parent.name}'")
    if not desc.startswith("Use when") or len(desc) > 60:
        problems.append(f"{f}: description is {len(desc)} characters or does not start 'Use when'")
    if raw and raw[0] not in "\"'" and (": " in raw or " #" in raw):
        problems.append(f"{f}: description holds ': ' or ' #' without quotes, so YAML would misread it")
want = {"code-recon", "code-build", "code-rootcause", "code-refactor", "code-worktree", "code-verdict", "code-probe",
        "code-lead-lanes", "code-lead-spec"}
if strict:
    if len(files) != 9:
        problems.append(f"strict: expected 9 skills, found {len(files)}")
    for n in sorted(want - {f.parent.name for f in files}):
        problems.append(f"strict: skill {n} is missing")
for p in problems:
    print(p)
print(f"skills: {len(files)} found; " + ("FAILED" if problems else "ok"))
sys.exit(1 if problems else 0)
PY

step "7 documents present now: tested-on sentence on one line, every relative link resolves"
python3 -I -B - <<'PY' || bad "documentation links or tested-on sentence"
import os, pathlib, re, sys
strict = os.environ.get("CODE_TEAM_STRICT") == "1"
docs = ["ADOPTION", "METHOD", "OPERATIONS", "ROLES", "SKILLS", "GROUNDS", "INSTALL", "AGENT-INSTALL", "PRIVACY", "TARGETS"]
wanted = ["README.md"] + [f"docs/{d}.md" for d in docs]
present = [n for n in ["README.md"] + sorted(str(p) for p in pathlib.Path("docs").glob("*.md")) if pathlib.Path(n).is_file()]
sentence = ("tested on hermes only; other targets follow the vendors' "
            "documented conventions and are untested.")
link = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
problems = []
if strict:
    problems += [f"strict: {n} is missing" for n in wanted if not pathlib.Path(n).is_file()]
for name in present:
    path = pathlib.Path(name)
    text = path.read_text(encoding="utf-8")
    lines = [" ".join(l.replace("\u2019", "'").lower().split()) for l in text.split("\n")]
    if not any(sentence in l for l in lines):
        problems.append(f"{name}: lacks the tested-on sentence on one line")
    fence = None
    for n, line in enumerate(text.split("\n"), 1):
        m = re.match(r"^[ \t]*(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m.group(1)[0] * len(m.group(1))
            elif m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        for target in link.findall(line):
            if re.match(r"^([a-z][a-z0-9+.\-]*:|#)", target, re.I):
                continue
            rel = target.split("#", 1)[0].split("?", 1)[0]
            if rel and not (path.parent / rel).exists():
                problems.append(f"{name}:{n}: broken link {target}")
for p in problems:
    print(p)
print(f"docs: {len(present)} present; " + ("FAILED" if problems else "links resolve; tested-on sentence present"))
sys.exit(1 if problems else 0)
PY

step "8 templates: the four records always; card-body, lanes and the charters may be absent until written"
python3 -I -B - <<'PY' || bad "templates"
import os, pathlib, sys
strict = os.environ.get("CODE_TEAM_STRICT") == "1"
t = pathlib.Path("tools/code-team/templates")
problems = []
for n in ("recon.md", "build.md", "verdict.md", "gate.md"):
    if not (t / n).is_file():
        problems.append(f"templates/{n} is missing")
for n in ("card-body.md", "lanes.md"):
    if (t / n).is_file():
        if not (t / n).read_text(encoding="utf-8").strip():
            problems.append(f"templates/{n} is empty")
    elif strict:
        problems.append(f"strict: templates/{n} is missing")
roles = t / "roles"
if roles.is_dir():
    names = sorted(p.name for p in roles.glob("*.md"))
    for n in names:
        if not (roles / n).read_text(encoding="utf-8").strip():
            problems.append(f"templates/roles/{n} is empty")
    if strict and names != ["builder.md", "orchestrator.md", "scout.md", "verifier.md"]:
        problems.append(f"strict: expected the four charters, found {names}")
    print(f"roles: {len(names)} charter(s) present")
else:
    if strict:
        problems.append("strict: templates/roles/ is missing")
    print("roles: folder absent (allowed until the charters are written)")
for p in problems:
    print(p)
sys.exit(1 if problems else 0)
PY

step "9 privacy scan (patterns always; the word list is external, named by CODE_TERMS_FILE)"
if [ -n "${CODE_TERMS_FILE:-}" ]; then echo "using the terms file named by CODE_TERMS_FILE"; fi
python3 -I -B scripts/privacy-scan.py --root . 2>&1 || bad "privacy scan"

step "10 installer round trip on a scratch prefix (dry run writes nothing; install places every discovered skill; uninstall leaves 0 files)"
p="$t/inst"
mkdir -p "$p"
export HOME="$p/home" XDG_DATA_HOME="$p/xdg" XDG_CONFIG_HOME="$p/xdgc"
mkdir -p "$HOME"
prefix="$p/prefix"
want=$(ls "$tools"/skills/*/SKILL.md 2>/dev/null | wc -l)
python3 -I -B install.py --target hermes --prefix "$prefix" --dry-run --yes >/dev/null 2>&1 || bad "dry-run"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "dry-run wrote $left file(s)"
python3 -I -B install.py --target hermes --prefix "$prefix" --yes >/dev/null 2>&1 || bad "install"
got=$(find "$prefix/.hermes/skills" -name SKILL.md 2>/dev/null | wc -l)
[ "$got" -eq "$want" ] || bad "install placed $got skill(s), the tree holds $want"
echo "installed $got of $want skill(s)"
python3 -I -B install.py --target hermes --prefix "$prefix" --uninstall >/dev/null 2>&1 || bad "uninstall"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"
echo "after uninstall: $left file(s) left"

step "11 hygiene: no backup, bytecode, env or log files in the tree"
junk=$(find . -path ./.git -prune -o \( -name '*.bak*' -o -name __pycache__ -o -name '.env*' -o -name '*.log' -o -name 'manifest-code-team.json' -o -name 'report.md' \) -print)
if [ -n "$junk" ]; then printf '%s\n' "$junk"; bad "stray files"; else echo "tree is clean of stray files"; fi

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
