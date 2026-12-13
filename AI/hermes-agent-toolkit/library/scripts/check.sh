#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
lib="tools/library"

step "1 unittest (ingest, lint, scaffold, installer, scanner, skills)"
out=$(python3 -I -B -m unittest discover -s tools/library/tests -t . 2>&1); rc=$?
printf '%s\n' "$out" | tail -3
[ $rc -eq 0 ] || bad "unittest tools/library/tests"

step "1b server tests: run only where the third-party 'mcp' package is importable"
if python3 -I -B -c 'import mcp' 2>/dev/null; then
  echo "mcp importable by python3: the server tests ran (tools/library/tests/test_libserver_server.py)"
else
  echo "SKIPPED: the 'mcp' package is not importable by python3, so the server tests (test_libserver_server.py) were skipped; the core, cli and hook tests ran. Install mcp to run them (docs/SERVER.md)."
fi

step "2 ingest self-test"
python3 -I -B "$lib/ingest.py" --self-test | tail -1 || bad "ingest self-test"
python3 -I -B "$lib/ingest.py" --self-test >/dev/null || bad "ingest self-test exit code"

step "3 lint: the example library passes, each fixture fires exactly its own check"
python3 -I -B "$lib/lint.py" --root "$lib/example/library" | tail -1
python3 -I -B "$lib/lint.py" --root "$lib/example/library" >/dev/null || bad "example library does not pass lint"
for check in orphan broken-link contradiction staleness tag page-size sha256-drift log-rotation; do
  o=$(python3 -I -B "$lib/lint.py" --root "$lib/tests/fixtures/$check"); rc=$?
  [ $rc -eq 1 ] || bad "fixture $check should exit 1, got $rc"
  printf '%s\n' "$o" | grep -q "^  $check:" || bad "fixture $check does not fire $check"
  other=$(printf '%s\n' "$o" | grep '^  ' | grep -vc "^  $check:")
  [ "$other" -eq 0 ] || bad "fixture $check fires $other other line(s)"
done

step "4 scaffold: a new library passes lint; a non-empty directory is refused"
t="$(mktemp -d)"
trap 'rm -rf "$t"' EXIT
python3 -I -B "$lib/init.py" "$t/lib" >/dev/null || bad "init"
python3 -I -B "$lib/lint.py" --root "$t/lib" | tail -1
python3 -I -B "$lib/lint.py" --root "$t/lib" >/dev/null || bad "scaffold does not pass lint"
python3 -I -B "$lib/init.py" "$t/lib" >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "init on a non-empty directory should exit 2, got $rc"

step "5 stdlib-only imports"
python3 -I -B - <<'PY' || bad "non-stdlib import"
import ast, pathlib, sys
local = {"tools", "tests", "libserver"}
lazy = {"tools/library/libserver/server.py"}   # the one allowed exception, imported lazily
bad = set()
for top in ("tools", "scripts", "install.py"):
    p = pathlib.Path(top)
    files = [p] if p.is_file() else sorted(p.rglob("*.py"))
    for f in files:
        if f.as_posix() in lazy:
            continue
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

step "6 privacy scan (patterns only; terms file is external)"
if [ -n "${LB_TERMS_FILE:-}" ]; then echo "using terms file from LB_TERMS_FILE"; fi
python3 -I -B scripts/privacy-scan.py --root . 2>&1 || bad "privacy scan"

step "7 documentation links and the tested-on sentence"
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

step "8 installer round trip on a scratch prefix"
p="$t/inst"
mkdir -p "$p"
export HOME="$p/home" XDG_DATA_HOME="$p/xdg" XDG_CONFIG_HOME="$p/xdgc"
mkdir -p "$HOME"
prefix="$p/prefix"
python3 -I -B install.py --target hermes --prefix "$prefix" --dry-run --yes >/dev/null || bad "dry-run"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "dry-run wrote $left file(s)"
python3 -I -B install.py --target hermes --prefix "$prefix" --yes >/dev/null || bad "install"
for s in library-curate library-ask library-fit; do
  [ -f "$prefix/.hermes/skills/$s/SKILL.md" ] || bad "install missed skill $s"
done
python3 -I -B install.py --target hermes --prefix "$prefix" --uninstall >/dev/null || bad "uninstall"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

step "9 live smoke test of the server (127.0.0.1 only, example library; skipped without mcp or when the port is taken)"
smoke=$(bash scripts/smoke-server.sh 2>&1); rc=$?
printf '%s\n' "$smoke" | tail -1
[ $rc -eq 0 ] || { printf '%s\n' "$smoke"; bad "smoke test"; }

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
