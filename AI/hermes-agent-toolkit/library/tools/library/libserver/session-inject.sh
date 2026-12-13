#!/usr/bin/env bash
#
# session-inject.sh - a Hermes `pre_llm_call` shell hook for the optional library server.
#
# Reads the hook payload (JSON) on stdin. On the first turn, with a non-empty
# `user_message`, it asks the local server's /suggest endpoint which compiled pages
# match and prints {"context": "..."} for Hermes to add to the message. The context
# holds page NAMES and one-line index summaries only, never page or raw text.
#
# Fail-open: when the server is down, slow, answers with nothing, or the payload is
# not what we expect, this script prints NOTHING and exits 0, and the turn goes on.
#
# Settings (all optional; every default is changeable):
#   LIBRARY_SERVER_PORT   port of the server on 127.0.0.1 (default 8731)
#   LIBRARY_HOOK_TIMEOUT  seconds to wait for the server (default 3)
# Needs: bash, curl, python3. It talks to 127.0.0.1 only.

set -u

port="${LIBRARY_SERVER_PORT:-8731}"
timeout="${LIBRARY_HOOK_TIMEOUT:-3}"

[ -t 0 ] && exit 0          # no payload on stdin (manual run): nothing to do
command -v curl >/dev/null 2>&1 || exit 0
command -v python3 >/dev/null 2>&1 || exit 0

# One python call turns the payload into a URL-encoded query (at most 500 characters),
# or into nothing when this is not the first turn or the message is empty.
query="$(python3 -I -B -c '
import json, sys, urllib.parse
try:
    d = json.load(sys.stdin)
    # Hermes puts the event fields under "extra"; a flat payload is accepted too.
    e = d.get("extra") if isinstance(d.get("extra"), dict) else {}
    first = e.get("is_first_turn", d.get("is_first_turn"))
    msg = e.get("user_message", d.get("user_message")) if first else ""
    if isinstance(msg, list):   # a multimodal turn: keep only the text parts
        msg = " ".join(p.get("text", "") for p in msg if isinstance(p, dict))
    msg = (msg or "").strip()
    print(urllib.parse.quote(msg[:500]) if msg else "")
except Exception:
    print("")
' 2>/dev/null)" || exit 0
[ -n "$query" ] || exit 0

curl -s --fail --max-time "$timeout" "http://127.0.0.1:${port}/suggest?q=${query}" 2>/dev/null \
  | python3 -I -B -c '
import json, sys
try:
    ctx = (json.load(sys.stdin).get("context") or "").strip()
    if ctx:
        print(json.dumps({"context": ctx}, ensure_ascii=False))
except Exception:
    pass
' 2>/dev/null

exit 0
