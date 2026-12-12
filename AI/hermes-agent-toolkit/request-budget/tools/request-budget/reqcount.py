#!/usr/bin/env python3
"""reqcount.py - measure per-session model-request usage from an agent log.

    python3 -I -B reqcount.py PATH [--threshold X] [--session SESSION]

Reads only PATH. A call line is any line containing `API call #<N>:` followed
by key=value fields; text before it (timestamp, level, logger) is ignored, and
lines without `API call #` are ignored (not counted as skipped).

Session key: the first bracketed group before `API call #` on the line, for
example `[abc]` gives `abc`; with no bracketed group the key is `(none)`.
Calls are grouped by key (interleaving is irrelevant). Within one key a call
numbered `#1` starts a new session segment. Segments are numbered in order of
their first call line.

The cache field is `cache=R/I`, optionally followed by ` (pct%)` and
optionally wrapped in square brackets.

Prints one line per session:
  SESSION n: calls=N input=I output=O total=T median_latency=L s
             cache_read_share=S write_calls=W large_input_calls=G
             calls_without_cache=C skipped=K

and a final RESULT line. Exit 0 ok, 1 empty/missing data, 2 bad usage.

Stdlib only. Reads only PATH. Writes nothing. No network.
"""

import argparse
import os
import re
import statistics
import sys

CALL_RE = re.compile(r"API call #(\d+):\s*(.*)$")
KEY_RE = re.compile(r"\[([^\]]*)\]")
NO_KEY = "(none)"
FIELD_RE = {
    "model": re.compile(r"(?:^|\s)model=(\S+)"),
    "provider": re.compile(r"(?:^|\s)provider=(\S+)"),
    "input": re.compile(r"(?:^|\s)in=(\d+)"),
    "output": re.compile(r"(?:^|\s)out=(\d+)"),
    "total": re.compile(r"(?:^|\s)total=(\d+)"),
    "latency": re.compile(r"(?:^|\s)latency=([0-9]+(?:\.[0-9]+)?)s"),
    "cache": re.compile(r"(?:^|[\s\[])cache=([0-9]+)/([0-9]+)"),
    "write": re.compile(r"(?:^|\s)write=(\d+)"),
}
REQUIRED = ("input", "output", "total", "latency")


class UsageError(Exception):
    """Bad usage or unreadable input (exit 2)."""


class Call:
    __slots__ = ("n", "model", "provider", "inp", "out", "total", "latency",
                 "cache_r", "cache_i", "has_cache", "write")

    def __init__(self, n, fields):
        self.n = n
        self.model = fields.get("model", "unknown")
        self.provider = fields.get("provider", "unknown")
        self.inp = int(fields["input"])
        self.out = int(fields["output"])
        self.total = int(fields["total"])
        self.latency = float(fields["latency"])
        cache = fields.get("cache")
        if cache is None:
            self.cache_r = 0
            self.cache_i = 0
            self.has_cache = False
        else:
            self.cache_r, self.cache_i = cache
            self.has_cache = True
        self.write = int(fields.get("write", "0"))


def parse_call(n, rest):
    """Return a Call for a well-formed `API call #N` line, or None if malformed."""
    fields = {}
    for key, rx in FIELD_RE.items():
        m = rx.search(rest)
        if m:
            if key == "cache":
                fields[key] = (int(m.group(1)), int(m.group(2)))
            else:
                fields[key] = m.group(1)
    for key in REQUIRED:
        if key not in fields:
            return None
    return Call(n, fields)


def session_key(prefix):
    """Return the first bracketed group of `prefix`, or NO_KEY."""
    m = KEY_RE.search(prefix)
    return m.group(1) if m else NO_KEY


def analyze(path, threshold):
    """Return (sessions, leading_skipped).

    Each session is {"calls": [Call, ...], "skipped": int}. Sessions are in
    order of their first call line. Calls are grouped by session key.
    """
    sessions = []
    current = {}  # key -> open session segment
    leading_skipped = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            m = CALL_RE.search(line)
            if not m:
                continue  # not a call line; ignore silently
            key = session_key(line[:m.start()])
            n = int(m.group(1))
            call = parse_call(n, m.group(2))
            seg = current.get(key)
            if call is None:
                # Malformed call line: skip and count.
                if seg is not None:
                    seg["skipped"] += 1
                else:
                    leading_skipped += 1
                continue
            if n == 1:
                seg = {"calls": [call], "skipped": 0}
                current[key] = seg
                sessions.append(seg)
            else:
                if seg is None:
                    leading_skipped += 1
                    continue
                seg["calls"].append(call)
    if sessions:
        sessions[0]["skipped"] += leading_skipped
    return sessions, leading_skipped


def median_latency(calls):
    return statistics.median([c.latency for c in calls])


def cache_share(calls):
    r = sum(c.cache_r for c in calls if c.has_cache)
    i = sum(c.cache_i for c in calls if c.has_cache)
    if i == 0:
        return 0.0
    return r / i


def summarize(session, threshold):
    calls = session["calls"]
    first_in = calls[0].inp if calls else 0
    limit = threshold * first_in
    large = sum(1 for c in calls if c.inp > limit)
    return {
        "calls": len(calls),
        "input": sum(c.inp for c in calls),
        "output": sum(c.out for c in calls),
        "total": sum(c.total for c in calls),
        "median_latency": median_latency(calls),
        "cache_read_share": cache_share(calls),
        "write_calls": sum(1 for c in calls if c.write > 0),
        "large_input_calls": large,
        "calls_without_cache": sum(1 for c in calls if not c.has_cache),
        "skipped": session["skipped"],
    }


def format_session(number, summary):
    return (
        f"SESSION {number}: "
        f"calls={summary['calls']} "
        f"input={summary['input']} "
        f"output={summary['output']} "
        f"total={summary['total']} "
        f"median_latency={summary['median_latency']}s "
        f"cache_read_share={summary['cache_read_share']:.4f} "
        f"write_calls={summary['write_calls']} "
        f"large_input_calls={summary['large_input_calls']} "
        f"calls_without_cache={summary['calls_without_cache']} "
        f"skipped={summary['skipped']}"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="reqcount.py",
        description="Measure per-session model-request usage from an agent log.",
    )
    parser.add_argument("path", help="log file to read")
    parser.add_argument("--threshold", type=float, default=5.0,
                        help="input-growth multiplier vs first call (default 5)")
    parser.add_argument("--session", type=int, default=None,
                        help="print only this 1-based session")
    args = parser.parse_args(argv)

    if not os.path.exists(args.path):
        print(f"reqcount: no such file: {args.path}", file=sys.stderr)
        return 2
    if os.path.isdir(args.path):
        print(f"reqcount: is a directory: {args.path}", file=sys.stderr)
        return 2
    if os.path.getsize(args.path) == 0:
        print("RESULT: NO CALLS")
        return 1

    try:
        sessions, _ = analyze(args.path, args.threshold)
    except OSError as exc:
        print(f"reqcount: cannot read {args.path}: {exc.strerror}", file=sys.stderr)
        return 2

    if not sessions:
        print("RESULT: NO CALLS")
        return 1

    chosen = [(i + 1, s) for i, s in enumerate(sessions)]
    if args.session is not None:
        if args.session < 1 or args.session > len(sessions):
            print("RESULT: NO CALLS")
            return 1
        chosen = [(args.session, sessions[args.session - 1])]

    for number, session in chosen:
        print(format_session(number, summarize(session, args.threshold)))
    print("RESULT: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
