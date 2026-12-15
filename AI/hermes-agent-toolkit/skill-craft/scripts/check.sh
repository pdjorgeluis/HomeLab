#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED as the last line only if all steps pass;
# otherwise print CHECKS FAILED as the last line and exit 1.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
# It validates whatever documents exist now and passes when none exist yet.
# The checker smoke run (step 2) needs tools/skill-craft/skillcheck.py and tests/fixtures/.
# SC_STRICT=1 also demands the complete file set (see scripts/doccheck.py), AGENTS.md excepted;
# SC_STRICT_AGENTS=1 on top of it demands AGENTS.md too.
# SC_TERMS_FILE names a private word list kept outside the project (read by the privacy scan).
# SC_NESTED=1 skips the unit tests (set by the tests of this script, which run it on scratch trees).
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
dc="scripts/doccheck.py"
strict_args=()
if [ "${SC_STRICT:-}" = "1" ]; then
  strict_args+=(--strict)
  [ "${SC_STRICT_AGENTS:-}" = "1" ] && strict_args+=(--strict-agents)
fi

step "1 unittest (documentation checks, privacy scanner, this script)"
if [ -n "${SC_NESTED:-}" ]; then
  echo "skipped: this run is started by a test of check.sh itself"
elif [ -d tests ]; then
  out=$(python3 -I -B -m unittest discover -s tests -t . 2>&1); rc=$?
  printf '%s\n' "$out" | tail -3
  [ $rc -eq 0 ] || bad "unittest tests"
else
  echo "no tests folder"
fi

step "2 checker smoke run: clean fixture prints nothing and exits 0; each bad fixture prints its rule id and exits as expected"
sc="tools/skill-craft/skillcheck.py"
smoke() {  # fixture-folder expected-exit-code
  local id="$1" want="$2" rule="${1%%-*}" flags=() out rc n
  if [ ! -f "$sc" ] || [ ! -d "tests/fixtures/$id" ]; then echo "smoke $id: checker or fixture missing"; return 1; fi
  [ -f "tests/fixtures/$id/FLAGS" ] && read -r -a flags < "tests/fixtures/$id/FLAGS"
  out=$(python3 -I -B "$sc" ${flags[@]+"${flags[@]}"} "tests/fixtures/$id" 2>/dev/null); rc=$?
  n=$(printf '%s' "$out" | grep -c .)
  if [ "$id" = clean ]; then
    [ -z "$out" ] && [ $rc -eq 0 ] || { echo "smoke clean: expected no output and rc=0, got rc=$rc ($n line(s))"; return 1; }
  else
    [ $rc -eq "$want" ] && [ "$n" -eq 1 ] && printf '%s\n' "$out" | grep -q ": $rule: " \
      || { echo "smoke $id: expected one $rule line and rc=$want, got rc=$rc ($n line(s))"; return 1; }
  fi
  echo "smoke $id: ok (rc=$rc)"
}
smoke_split() {  # part-b-file expected-exit-code
  local out rc dir="tests/fixtures/split"
  if [ ! -f "$sc" ] || [ ! -d "$dir" ]; then echo "smoke split: checker or fixture missing"; return 1; fi
  out=$(python3 -I -B "$sc" --split "$dir/original.md" "$dir/part-a.md" "$dir/$1" 2>/dev/null); rc=$?
  [ $rc -eq "$2" ] || { echo "smoke split $1: expected rc=$2, got rc=$rc"; return 1; }
  if [ "$2" -eq 1 ]; then printf '%s\n' "$out" | grep -q ': SP1: ' || { echo "smoke split $1: no SP1 line"; return 1; }
  else [ -z "$out" ] || { echo "smoke split $1: expected no output"; return 1; }; fi
  echo "smoke split $1: ok (rc=$rc)"
}
smoke_ok=1
for spec in clean:0 SK1:1 SK2:1 SK3:1 SK4:1 SK5:1 SK5-prefix:1 SK6:1 SK7:0 SK8:0 SK9:1; do
  smoke "${spec%%:*}" "${spec##*:}" || smoke_ok=0
done
smoke_split part-b.md 1 || smoke_ok=0
smoke_split part-b-full.md 0 || smoke_ok=0
[ $smoke_ok -eq 1 ] || bad "checker smoke run"
python3 -I -B "$sc" /nonexistent-dir-xyz >/dev/null 2>&1; [ $? -eq 2 ] || bad "checker smoke run: a missing folder must exit 2"

step "3 required files (only with SC_STRICT=1)"
python3 -I -B "$dc" --checks files ${strict_args[@]+"${strict_args[@]}"} || bad "required files"

step "4 documents present now: tested-on sentence on one line, every relative link resolves"
python3 -I -B "$dc" --checks docs || bad "documentation links or tested-on sentence"

step "5 tags: every [docs: ID] and [help: ID] is defined in GROUNDS; every \`hermes ...\` span is tagged"
python3 -I -B "$dc" --checks tags || bad "tag check"

step "6 privacy scan (patterns always; the word list is external, named by SC_TERMS_FILE)"
if [ -n "${SC_TERMS_FILE:-}" ]; then echo "using the terms file named by SC_TERMS_FILE"; fi
python3 -I -B scripts/privacy-scan.py --root . 2>&1 || bad "privacy scan"

step "7 hygiene: no report, backup, bytecode or env files in the tree"
python3 -I -B "$dc" --checks hygiene || bad "stray files"

step "8 stdlib-only imports; syntax valid for Python 3.10"
python3 -I -B - <<'PY' || bad "non-stdlib import or syntax newer than 3.10"
import ast, pathlib, sys
local = {"tests", "scripts", "tools"}
bad = set()
for top in ("scripts", "tests", "tools"):
    for f in sorted(pathlib.Path(top).rglob("*.py")):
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
for b in sorted(bad):
    print(b)
print("imports: " + ("problems found" if bad else "stdlib only; parses as Python 3.10"))
sys.exit(1 if bad else 0)
PY

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
