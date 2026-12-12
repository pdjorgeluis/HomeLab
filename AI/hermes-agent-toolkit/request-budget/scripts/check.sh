#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }

step "1 unittest (request-budget measuring tool)"
out=$(python3 -I -B -m unittest discover -s tools/request-budget/tests -t . 2>&1); rc=$?
printf '%s\n' "$out" | tail -3
[ $rc -eq 0 ] || bad "unittest tools/request-budget/tests"

step "2 reqcount on the named synthetic fixture (A3)"
ex="examples/reqcount-sessions.log"
if [ -f "$ex" ]; then
  out=$(python3 -I -B tools/request-budget/reqcount.py "$ex"); rc=$?
  printf '%s\n' "$out" | tail -2
  [ $rc -eq 0 ] || bad "reqcount example rc=$rc"
  printf '%s\n' "$out" | grep -q 'SESSION 1: calls=3 input=900 output=350 total=1250' \
    || bad "reqcount example session 1 numbers"
  printf '%s\n' "$out" | grep -q 'cache_read_share=0.0889' \
    || bad "reqcount example session 1 cache share"
else
  echo "NOTE: no example folder yet (the prose card supplies it)"
fi

step "2b reqcount on the real-format fixture (Q1-Q4, exact)"
rf="examples/real-format.log"
if [ -f "$rf" ]; then
  want='SESSION 1: calls=3 input=3400 output=30 total=3430 median_latency=1.5s cache_read_share=0.7917 write_calls=3 large_input_calls=0 calls_without_cache=1 skipped=0
SESSION 2: calls=2 input=1100 output=45 total=1145 median_latency=2.5s cache_read_share=0.6667 write_calls=2 large_input_calls=0 calls_without_cache=1 skipped=0
RESULT: OK'
  got=$(python3 -I -B tools/request-budget/reqcount.py "$rf"); rc=$?
  printf '%s\n' "$got" | tail -3
  [ $rc -eq 0 ] || bad "real-format fixture rc=$rc"
  [ "$got" = "$want" ] || bad "real-format fixture output differs"
else
  echo "NOTE: no real-format fixture present"
fi

step "3 stdlib-only imports (A5)"
python3 -I -B - <<'PY' || bad "A5 non-stdlib import"
import ast, pathlib, sys
local = {"tools", "tests"}
bad = set()
for top in ("tools", "scripts", "install.py"):
    p = pathlib.Path(top)
    files = [p] if p.is_file() else sorted(p.rglob("*.py"))
    for f in files:
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module]
            for n in names:
                root = n.split(".")[0]
                if root not in sys.stdlib_module_names and root not in local:
                    bad.add(f"{f}: {n}")
print("imports: " + ("non-stdlib: " + ", ".join(sorted(bad)) if bad else "stdlib only"))
sys.exit(1 if bad else 0)
PY

step "4 privacy scan (patterns only; no terms file)"
python3 -I -B scripts/privacy-scan.py --root . || bad "privacy scan"

step "6 documentation links and the tested-on sentence (A10)"
python3 -I -B - <<'PY' || bad "A10 documentation links or tested-on sentence"
import pathlib, re, sys
required = ["README.md"] + sorted(str(p) for p in pathlib.Path("docs").glob("*.md"))
sentence = ("tested on hermes only; other targets follow vendors' "
            "documented conventions and are untested")
link = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
problems = []
for name in required:
    path = pathlib.Path(name)
    if not path.is_file():
        problems.append(f"{name}: missing")
        continue
    text = path.read_text(encoding="utf-8")
    flat = " ".join(text.replace("\u2019", "'").lower().split())
    if sentence not in flat:
        problems.append(f"{name}: lacks the tested-on sentence")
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
print("docs: " + ("FAILED" if problems else "links resolve; tested-on sentence present"))
sys.exit(1 if problems else 0)
PY

step "7 installer round trip on a scratch prefix (A6)"
p="$(mktemp -d)"
trap 'rm -rf "$p"' EXIT
export HOME="$p/home" XDG_DATA_HOME="$p/xdg" XDG_CONFIG_HOME="$p/xdgc"
mkdir -p "$HOME"
prefix="$p/prefix"
python3 -I -B install.py --target hermes --prefix "$prefix" --dry-run --yes >/dev/null || bad "dry-run"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "dry-run wrote $left file(s)"
python3 -I -B install.py --target hermes --prefix "$prefix" --yes >/dev/null || bad "install"
for s in request-budget request-budget-claude request-budget-capped-tier; do
  [ -f "$prefix/.hermes/skills/$s/SKILL.md" ] || bad "install missed skill $s"
done
python3 -I -B install.py --uninstall --prefix "$prefix" >/dev/null || bad "uninstall"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
