#!/usr/bin/env bash
# Runs the agent-planning-tools checks from inside the HomeLab repository.
#
# The snapshot's own scripts/check.sh also scans the git history of whatever
# repository it sits in. Inside HomeLab that history is not the tool's history,
# so this wrapper runs the same checks and scans a scratch copy of the files
# (no history) instead. The snapshot itself is never modified.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
src="$here/agent-planning-tools"
fail=0
step() { printf '== %s\n' "$1"; }
bad() { printf 'FAILED: %s\n' "$1"; fail=1; }

cd "$src" || exit 2
for d in lib/aptlib/tests tools/metis/tests tools/momus/tests tests; do
  step "unittest $d"
  out=$(python3 -I -m unittest discover -s "$d" -t . 2>&1); rc=$?
  printf '%s\n' "$out" | tail -3
  [ $rc -eq 0 ] || bad "unittest $d"
done

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

step "privacy scan (files only, scratch copy without history)"
mkdir "$tmp/copy"
(cd "$src" && tar --exclude=__pycache__ -cf - .) | tar -xf - -C "$tmp/copy"
python3 -I "$src/scripts/privacy-scan.py" --root "$tmp/copy" || bad "privacy scan"

step "momus offline (deterministic layer)"
printf 'A spec that cites no files.\n' > "$tmp/spec.md"
out=$(HOME="$tmp/home" APT_LOG_DIR="$tmp/logs" python3 -I tools/momus/momus.py --backend none "$tmp/spec.md"); rc=$?
printf '%s\n' "$out" | head -2
{ [ $rc -eq 0 ] && printf '%s\n' "$out" | head -1 | grep -q '^\[momus\]'; } || bad "momus offline"

step "installer round trip (scratch prefix)"
p="$tmp/prefix"
python3 -I install.py --tools all --target hermes --prefix "$p" --yes >/dev/null || bad "install"
python3 -I install.py --uninstall --prefix "$p" >/dev/null || bad "uninstall"
left=$(find "$p" -type f 2>/dev/null | wc -l)
[ "$left" -eq 0 ] || bad "uninstall left $left file(s)"

if [ $fail -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "CHECKS FAILED"; exit 1; fi
