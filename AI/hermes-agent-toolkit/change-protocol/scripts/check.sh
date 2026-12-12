#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Set CP_TERMS_FILE to a terms file to add the private-term scan to step 5;
# without it only the pattern checks run. Every python call is `python3 -I -B`
# so that no bytecode is written into the tree.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
chk="tools/changeprotocol/chgcheck.py"
tpl="tools/changeprotocol/templates"

step "1 unittest (checker, then installer and scanner)"
for d in tools/changeprotocol/tests tests; do
  out=$(python3 -I -B -m unittest discover -s "$d" -t . 2>&1); rc=$?
  printf '%s\n' "$out" | tail -3
  [ $rc -eq 0 ] || bad "unittest $d"
done

step "2 shell assertions A2, A3, A5"
python3 -I -B "$chk" --kind entry "$tpl/changelog-entry.md" >/dev/null; rc=$?
[ $rc -eq 1 ] || bad "A2 entry template must fail with rc=1 (got $rc)"
python3 -I -B "$chk" --kind runbook "$tpl/rollback-runbook.md" >/dev/null; rc=$?
[ $rc -eq 1 ] || bad "A3 runbook template must fail with rc=1 (got $rc)"
python3 -I -B "$chk" --kind entry /nonexistent >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "A5 missing path must exit 2 (got $rc)"
python3 -I -B "$chk" --kind entry tools >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "A5 directory must exit 2 (got $rc)"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
: > "$tmp/empty.md"
python3 -I -B "$chk" --kind entry "$tmp/empty.md" >/dev/null; rc=$?
[ $rc -eq 1 ] || bad "A5 empty file must exit 1 (got $rc)"

step "3 worked example (A4)"
ex="tools/changeprotocol/example"
if [ -d "$ex" ]; then
  python3 -I -B "$chk" --kind changelog "$ex/CHANGELOG.md" >/dev/null || bad "A4 example changelog"
  for f in "$ex"/runbooks/*.md; do
    [ -e "$f" ] || { bad "A4 example has no runbooks"; break; }
    python3 -I -B "$chk" --kind runbook "$f" >/dev/null || bad "A4 example runbook $f"
  done
else
  echo "NOTE: no example folder yet (the prose card supplies it)"
fi

step "4 stdlib-only imports (A7)"
python3 -I -B - <<'PY' || bad "A7 non-stdlib import"
import ast, pathlib, sys
local = {"tools", "tests", "lib"}
bad = set()
for top in ("tools", "lib", "tests", "scripts", "install.py"):
    p = pathlib.Path(top)
    for f in ([p] if p.is_file() else sorted(p.rglob("*.py"))):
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

step "5 privacy scan (A9, patterns; files and history)"
scan_args=()
[ -n "${CP_TERMS_FILE:-}" ] && scan_args+=(--terms-file "$CP_TERMS_FILE")
here=$(pwd -P)
top=$(git rev-parse --show-toplevel 2>/dev/null) && top=$(cd "$top" && pwd -P) || top=""
if [ -n "$top" ] && [ "$top" != "$here" ]; then
  # Inside a larger repository: its history is not this project's history.
  scan_copy=$(mktemp -d)
  trap 'rm -rf "$tmp" "$scan_copy"' EXIT
  tar -c --exclude=.git --exclude=__pycache__ . | tar -x -C "$scan_copy"
  echo "NOTE: this folder sits inside a larger git repository; scanned this project's files only (the outer repository's history is not part of it)"
  python3 -I -B scripts/privacy-scan.py --root "$scan_copy" "${scan_args[@]}" || bad "privacy scan"
else
  python3 -I -B scripts/privacy-scan.py --root . "${scan_args[@]}" || bad "privacy scan"
fi

step "6 installer round trip on a scratch prefix (A8)"
p="$tmp/prefix"
export HOME="$tmp/home" XDG_DATA_HOME="$tmp/xdg" XDG_CONFIG_HOME="$tmp/xdgc"
mkdir -p "$HOME"
python3 -I -B install.py --target hermes --prefix "$p" --dry-run --yes >/dev/null || bad "dry-run"
left=$(find "$p" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "dry-run wrote $left file(s)"
python3 -I -B install.py --target hermes --prefix "$p" --yes >/dev/null || bad "install"
[ -f "$p/tools/changeprotocol/chgcheck.py" ] || bad "install missed the checker"
python3 -I -B install.py --uninstall --prefix "$p" >/dev/null || bad "uninstall"
left=$(find "$p" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

step "7 documentation links and the tested-on sentence (A12)"
python3 -I -B - <<'PY' || bad "A12 documentation links or tested-on sentence"
import pathlib, re, sys
required = ["README.md", "NOTICE.md", "CHANGELOG.md"] + sorted(
    str(p) for p in pathlib.Path("docs").glob("*.md"))
optional = ["AGENTS.md", "tools/changeprotocol/SKILL.md"]
sentence = ("tested on hermes only; other targets follow the vendors' "
            "documented conventions and are untested")
link = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
problems = []
for name in required + [n for n in optional if pathlib.Path(n).is_file()]:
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
        if fence is not None or name == "tools/changeprotocol/SKILL.md":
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

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
