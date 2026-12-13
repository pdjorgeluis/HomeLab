#!/usr/bin/env bash
# Runs every check. Exit 0 and print ALL CHECKS PASSED only if all steps pass.
# Every python call is `python3 -I -B` so no bytecode is written into the tree.
set -u
cd "$(dirname "$0")/.." || exit 2
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }
tools="tools/mcp-stack"
fake="$tools/tests/fixtures/fake-hermes"
t="$(mktemp -d)"
trap 'rm -rf "$t"' EXIT

step "1 unittest (matrix, size, installer, scanner, skills, data)"
out=$(python3 -I -B -m unittest discover -s tools/mcp-stack/tests -t . 2>&1); rc=$?
printf '%s\n' "$out" | tail -3
[ $rc -eq 0 ] || bad "unittest tools/mcp-stack/tests"

step "1b size-tool tests: run only where the third-party 'mcp' package is importable"
if python3 -I -B -c 'import mcp' 2>/dev/null; then
  echo "mcp importable by python3: the mcpsize server tests ran (tools/mcp-stack/tests/test_size.py)"
else
  echo "SKIPPED: the 'mcp' package is not importable by python3, so the mcpsize server tests (test_size.py) were skipped; every other test ran. Install mcp to run them (docs/OPERATIONS.md)."
fi

step "2 matrix of the invented stub equals the stored expected output, and ends RESULT: OK"
python3 -I -B "$tools/mcpmatrix.py" --hermes "$fake" --profiles alpha,beta,gamma > "$t/matrix.txt"; rc=$?
tail -1 "$t/matrix.txt"
[ $rc -eq 0 ] || bad "matrix exit code $rc, expected 0"
cmp -s "$t/matrix.txt" "$tools/tests/fixtures/expected-matrix.txt" || bad "matrix output differs from tests/fixtures/expected-matrix.txt"
cmp -s "$t/matrix.txt" "$tools/example/matrix-output.txt" || bad "matrix output differs from example/matrix-output.txt"

step "3 matrix: a line it cannot parse fails loudly (exit 1); hermes missing exits 2"
mkdir -p "$t/fk"; cp -R "$tools/tests/fixtures/fake-hermes.d/." "$t/fk/"
printf 'this is not a table row\n' >> "$t/fk/beta.list.txt"
FAKE_HERMES_DIR="$t/fk" python3 -I -B "$tools/mcpmatrix.py" --hermes "$fake" --profiles alpha,beta,gamma > "$t/unp.txt"; rc=$?
tail -1 "$t/unp.txt"
[ $rc -eq 1 ] || bad "unparsed line should exit 1, got $rc"
tail -1 "$t/unp.txt" | grep -q '^RESULT: UNPARSED 1 line(s)$' || bad "unparsed result line"
python3 -I -B "$tools/mcpmatrix.py" --hermes "$t/no-such-hermes" --profiles alpha >/dev/null 2>&1; rc=$?
[ $rc -eq 2 ] || bad "hermes missing should exit 2, got $rc"

step "4 stdlib-only imports (the 'mcp' client only inside a function of mcpsize.py)"
python3 -I -B - <<'PY' || bad "non-stdlib import"
import ast, pathlib, sys
local = {"tools", "tests"}
lazy = {"tools/mcp-stack/mcpsize.py": {"mcp"},
        "tools/mcp-stack/tests/fixtures/tiny_server.py": {"mcp", "uvicorn"}}   # only inside functions
bad = set()
for top in ("tools", "scripts", "install.py"):
    p = pathlib.Path(top)
    files = [p] if p.is_file() else sorted(p.rglob("*.py"))
    for f in files:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        allowed = lazy.get(f.as_posix(), set())
        top_level = {id(n) for n in tree.body}
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module]
            for n in names:
                root = n.split(".")[0]
                if root in sys.stdlib_module_names or root in local:
                    continue
                if root in allowed and id(node) not in top_level:
                    continue
                bad.add(f"{f}: {n}")
print("imports: " + ("non-stdlib: " + ", ".join(sorted(bad)) if bad else "stdlib only (mcp lazily, inside functions)"))
sys.exit(1 if bad else 0)
PY

step "5 skills: description at most 60 characters starting 'Use when', and '## When to Use'"
python3 -I -B - <<'PY' || bad "skill frontmatter or section"
import pathlib, re, sys
problems = []
for f in sorted(pathlib.Path("tools/mcp-stack/skills").glob("*/SKILL.md")):
    text = f.read_text(encoding="utf-8")
    m = re.search(r"^description:\s*(.*)$", text, re.M)
    d = m.group(1).strip() if m else ""
    if not d.startswith("Use when") or len(d) > 60:
        problems.append(f"{f}: description {len(d)} chars / does not start 'Use when'")
    if "\n## When to Use\n" not in text:
        problems.append(f"{f}: no '## When to Use'")
for p in problems:
    print(p)
print("skills: " + ("FAILED" if problems else "ok"))
sys.exit(1 if problems else 0)
PY

step "6 privacy scan (patterns only; terms file is external)"
if [ -n "${MS_TERMS_FILE:-}" ]; then echo "using terms file from MS_TERMS_FILE"; fi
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
for s in mcp-fit mcp-provision; do
  [ -f "$prefix/.hermes/skills/$s/SKILL.md" ] || bad "install missed skill $s"
done
python3 -I -B install.py --target hermes --prefix "$prefix" --uninstall >/dev/null || bad "uninstall"
left=$(find "$prefix" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

step "9 hygiene: no backup, bytecode, env or log files in the tree"
junk=$(find . -path ./.git -prune -o \( -name '*.bak*' -o -name __pycache__ -o -name '.env*' -o -name '*.log' \) -print)
if [ -n "$junk" ]; then printf '%s\n' "$junk"; bad "stray files"; else echo "tree is clean of stray files"; fi

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
