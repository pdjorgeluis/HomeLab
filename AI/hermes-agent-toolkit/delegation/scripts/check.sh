#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }

step "1 unittest (checker, installer, scanner, skills)"
out=$(python3 -I -B -m unittest discover -s tools/delegation/tests -t . 2>&1); rc=$?
printf '%s\n' "$out" | tail -3
[ $rc -eq 0 ] || bad "unittest tools/delegation/tests"

step "2 checker: examples pass, unfilled templates are rejected"
cc="tools/delegation/cardcheck.py"
for f in tools/delegation/example/card-*.md; do
  python3 -I -B "$cc" --kind card "$f" >/dev/null || bad "example $f does not pass"
done
python3 -I -B "$cc" --kind gate tools/delegation/example/gate.md >/dev/null || bad "example gate does not pass"
python3 -I -B "$cc" --kind card tools/delegation/templates/card.md >/dev/null; rc=$?
[ $rc -eq 1 ] || bad "card template should exit 1, got $rc"
python3 -I -B "$cc" --kind gate tools/delegation/templates/gate.md >/dev/null; rc=$?
[ $rc -eq 1 ] || bad "gate template should exit 1, got $rc"
python3 -I -B "$cc" --kind card /nonexistent >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "missing path should exit 2, got $rc"

step "3 stdlib-only imports"
python3 -I -B - <<'PY' || bad "non-stdlib import"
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

step "4 privacy scan (patterns only; terms file is external)"
if [ -n "${DG_TERMS_FILE:-}" ]; then echo "using terms file from DG_TERMS_FILE"; fi
python3 -I -B scripts/privacy-scan.py --root . 2>&1 || bad "privacy scan"

step "5 documentation links and the tested-on sentence"
python3 -I -B - <<'PY' || bad "documentation links or tested-on sentence"
import pathlib, re, sys
required = ["README.md"] + sorted(str(p) for p in pathlib.Path("docs").glob("*.md"))
sentence = ("tested on hermes only; other targets follow the vendors' "
            "documented conventions and are untested.")
link = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
problems = []
for name in required:
    path = pathlib.Path(name)
    if not path.is_file():
        problems.append(f"{name}: missing")
        continue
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
print("docs: " + ("FAILED" if problems else "links resolve; tested-on sentence present"))
sys.exit(1 if problems else 0)
PY

step "6 installer round trip on a scratch prefix"
p="$(mktemp -d)"
trap 'rm -rf "$p"' EXIT
export HOME="$p/home" XDG_DATA_HOME="$p/xdg" XDG_CONFIG_HOME="$p/xdgc"
mkdir -p "$HOME"
prefix="$p/prefix"
python3 -I -B install.py --target hermes --prefix "$prefix" --dry-run --yes >/dev/null || bad "dry-run"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "dry-run wrote $left file(s)"
python3 -I -B install.py --target hermes --prefix "$prefix" --yes >/dev/null || bad "install"
for s in delegation-coordinator delegation-lead delegation-fit; do
  [ -f "$prefix/.hermes/skills/$s/SKILL.md" ] || bad "install missed skill $s"
done
python3 -I -B install.py --target hermes --prefix "$prefix" --uninstall >/dev/null || bad "uninstall"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
