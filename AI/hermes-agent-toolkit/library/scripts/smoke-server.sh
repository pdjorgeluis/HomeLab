#!/usr/bin/env bash
# Live smoke test of the optional server, on the example library only, on 127.0.0.1 only.
#
#   LIBRARY_PYTHON=/path/to/python-with-mcp bash scripts/smoke-server.sh     (default python: python3)
#   LIBRARY_SMOKE_PORT=8799                                                  (default 8799)
#
# Starts the server in the background, checks /health, /suggest, an MCP initialize and a
# library_search call over streamable HTTP at /mcp, the hook script (server up, then down),
# that the socket is loopback-only and that the example library is byte-for-byte unchanged,
# then stops the server and checks the port is free again.
# Exit 0 = all passed, OR skipped with a message (no `mcp` importable, or the port is taken).
# Exit 1 = a check failed.
set -u
cd "$(dirname "$0")/.." || exit 2
py="${LIBRARY_PYTHON:-python3}"
port="${LIBRARY_SMOKE_PORT:-8799}"
example="$PWD/tools/library/example/library"
fail=0
bad() { printf 'SMOKE FAILED: %s\n' "$1"; fail=1; }

if ! "$py" -I -B -c 'import mcp' 2>/dev/null; then
  echo "SMOKE SKIPPED: the 'mcp' package is not importable by '$py' (set LIBRARY_PYTHON to an interpreter that has it)"
  exit 0
fi
if [ "$(ss -ltn 2>/dev/null | grep -c ":${port} ")" -ne 0 ]; then
  echo "SMOKE SKIPPED: port ${port} is already in use (set LIBRARY_SMOKE_PORT to a free port)"
  exit 0
fi
command -v curl >/dev/null 2>&1 || { echo "SMOKE SKIPPED: curl not found"; exit 0; }

work="$(mktemp -d)"
tree_sum() { (cd "$example" && find . -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1); }
before="$(tree_sum)"
pid=""
stop() {
  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null; fi
  pid=""
}
trap 'stop; rm -rf "$work"' EXIT

LIBRARY_ROOT="$example" LIBRARY_SERVER_PORT="$port" "$py" -I -B tools/library/libserver/server.py >"$work/server.out" 2>"$work/server.err" &
pid=$!
up=0
for _ in $(seq 1 50); do
  if curl -s --max-time 1 "http://127.0.0.1:${port}/health" >/dev/null 2>&1; then up=1; break; fi
  kill -0 "$pid" 2>/dev/null || break
  sleep 0.2
done
if [ "$up" -ne 1 ]; then bad "the server did not come up"; sed 's/^/  server: /' "$work/server.err" "$work/server.out"; echo "CHECKS FAILED (smoke)"; exit 1; fi
echo "server up on 127.0.0.1:${port} (pid ${pid})"

health="$(curl -s "http://127.0.0.1:${port}/health")"
echo "health: $health"
printf '%s' "$health" | "$py" -I -B -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("status")=="ok" else 1)' || bad "/health is not status ok"

sug="$(curl -s "http://127.0.0.1:${port}/suggest?q=when%20to%20plant%20garlic")"
echo "suggest: $sug"
SUG="$sug" EX="$example" "$py" -I -B - <<'PY' || bad "/suggest does not name only example pages"
import json, os, re, sys
ctx = json.loads(os.environ["SUG"]).get("context", "")
names = set(re.findall(r"\[\[([^\]]+)\]\]", ctx))
have = {f[:-3] for d in ("entities", "concepts", "comparisons", "queries")
        for f in os.listdir(os.path.join(os.environ["EX"], d)) if f.endswith(".md")}
print("suggest names:", sorted(names))
sys.exit(0 if names and names <= have and "raw/" not in ctx else 1)
PY

URL="http://127.0.0.1:${port}/mcp" "$py" -I -B - <<'PY' || bad "MCP initialize / library_search over streamable HTTP failed"
import asyncio, os, sys
from mcp.client import Client

async def main():
    async with Client(os.environ["URL"]) as c:
        tools = sorted(t.name for t in (await c.list_tools()).tools)
        print("tools:", tools)
        res = await c.call_tool("library_search", {"query": "compost"})
        text = "".join(getattr(p, "text", "") for p in res.content)
        print("library_search ->", text.replace("\n", " ")[:160])
        return 0 if "composting" in text and len(tools) == 5 else 1

sys.exit(asyncio.run(main()))
PY

hook="$(echo '{"is_first_turn": true, "user_message": "when to plant garlic"}' | LIBRARY_SERVER_PORT="$port" bash tools/library/libserver/session-inject.sh)"
echo "hook (server up): $hook"
printf '%s' "$hook" | "$py" -I -B -c 'import json,sys; sys.exit(0 if "context" in json.load(sys.stdin) else 1)' || bad "hook printed no context JSON while the server was up"

listen="$(ss -ltn 2>/dev/null | grep ":${port} ")"
echo "listening: $listen"
printf '%s\n' "$listen" | grep -q "127.0.0.1:${port}" || bad "not listening on 127.0.0.1:${port}"
printf '%s\n' "$listen" | grep -qE "0\.0\.0\.0:${port}|\[::\]:${port}|\*:${port}" && bad "listening on a non-loopback address"

stop
sleep 0.5
left="$(ss -ltn 2>/dev/null | grep -c ":${port} ")"
echo "port ${port} listeners after stop: $left"
[ "$left" -eq 0 ] || bad "port ${port} is still in use after stop"

hook="$(echo '{"is_first_turn": true, "user_message": "when to plant garlic"}' | LIBRARY_SERVER_PORT="$port" bash tools/library/libserver/session-inject.sh)"; rc=$?
echo "hook (server down): [${hook}] rc=$rc"
{ [ -z "$hook" ] && [ "$rc" -eq 0 ]; } || bad "hook was not silent and fail-open with the server down"

[ "$(tree_sum)" = "$before" ] || bad "the example library changed during the smoke test"

if [ "$fail" -eq 0 ]; then echo "SMOKE PASSED"; else echo "CHECKS FAILED (smoke)"; exit 1; fi
