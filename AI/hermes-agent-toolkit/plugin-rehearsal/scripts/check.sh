#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED as the last line only if all steps pass;
# otherwise print CHECKS FAILED as the last line and exit 1.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
# It validates whatever documents exist now and passes when none exist yet.
# PR_STRICT=1 also demands the complete file set (see scripts/doccheck.py), AGENTS.md excepted;
# PR_STRICT_AGENTS=1 on top of it demands AGENTS.md too.
# PR_TERMS_FILE names a private word list kept outside the project (read by the privacy scan).
# PR_NESTED=1 skips the unit tests (set by the tests of this script, which run it on scratch trees).
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
dc="scripts/doccheck.py"
strict_args=()
if [ "${PR_STRICT:-}" = "1" ]; then
  strict_args+=(--strict)
  [ "${PR_STRICT_AGENTS:-}" = "1" ] && strict_args+=(--strict-agents)
fi

step "1 unittest (documentation checks, privacy scanner, this script)"
if [ -n "${PR_NESTED:-}" ]; then
  echo "skipped: this run is started by a test of check.sh itself"
elif [ -d tests ]; then
  out=$(python3 -I -B -m unittest discover -s tests -t . 2>&1); rc=$?
  printf '%s\n' "$out" | tail -3
  [ $rc -eq 0 ] || bad "unittest tests"
else
  echo "no tests folder"
fi

step "2 required files (only with PR_STRICT=1)"
python3 -I -B "$dc" --checks files ${strict_args[@]+"${strict_args[@]}"} || bad "required files"

step "3 documents present now: tested-on sentence on one line, relative links, profile delete blocks"
python3 -I -B "$dc" --checks docs || bad "documentation links or tested-on sentence"

step "4 tags: every [docs: ID] and [help: ID] is defined in GROUNDS; every \`hermes ...\` span is tagged"
python3 -I -B "$dc" --checks tags || bad "tag check"

step "5 privacy scan (patterns always; the word list is external, named by PR_TERMS_FILE)"
if [ -n "${PR_TERMS_FILE:-}" ]; then echo "using the terms file named by PR_TERMS_FILE"; fi
python3 -I -B scripts/privacy-scan.py --root . 2>&1 || bad "privacy scan"

step "6 hygiene: no report, backup, bytecode or env files in the tree"
python3 -I -B "$dc" --checks hygiene || bad "stray files"

step "7 stdlib-only imports; syntax valid for Python 3.10"
python3 -I -B - <<'PY' || bad "non-stdlib import or syntax newer than 3.10"
import ast, pathlib, sys
local = {"tests", "scripts"}
bad = set()
for top in ("scripts", "tests"):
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
