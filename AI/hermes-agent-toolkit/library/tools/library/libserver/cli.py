#!/usr/bin/env python3
"""Run the library operations without the server (stdlib only).

    python3 -I -B tools/library/libserver/cli.py COMMAND [ARGS] [--root DIR]

Commands: search QUERY [--max-results N] | read PAGE | index | log [N] | query QUESTION | inject MESSAGE
The root comes from --root DIR or the variable LIBRARY_ROOT; with neither, exit 2.
Exit codes: 0 done, 1 the request could not be answered (page not found...), 2 usage or bad root.
"""

import argparse
import json
import os
import sys

_PARENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/library
if _PARENT not in sys.path:  # `python3 -I` does not put the script's folder on the path
    sys.path.insert(0, _PARENT)

from libserver.core import Library, LibraryError  # noqa: E402


def build_parser():
    p = argparse.ArgumentParser(prog="cli.py", description="Read-only library operations.")
    p.add_argument("--root", metavar="DIR", help="library root (else the variable LIBRARY_ROOT)")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search", help="keyword search over compiled pages")
    s.add_argument("words", nargs="+")
    s.add_argument("--max-results", type=int, default=5)
    sub.add_parser("read", help="print one compiled page's body").add_argument("page")
    sub.add_parser("index", help="print index.md")
    sub.add_parser("log", help="print the last N log entries").add_argument("n", nargs="?", type=int, default=10)
    sub.add_parser("query", help="extract from matching pages, with [[wikilink]] citations").add_argument("words", nargs="+")
    sub.add_parser("inject", help="print the session-start context JSON").add_argument("words", nargs="+")
    return p


def main(argv=None):
    parser = build_parser()
    # --root may stand before or after the command: pull it out first.
    argv = list(sys.argv[1:] if argv is None else argv)
    root = None
    if "--root" in argv:
        i = argv.index("--root")
        if i + 1 >= len(argv):
            print("cli.py: --root needs a directory", file=sys.stderr)
            return 2
        root = argv[i + 1]
        del argv[i:i + 2]
    try:
        a = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code not in (0, None) else 0
    root = root or os.environ.get("LIBRARY_ROOT", "")
    if not root:
        print("cli.py: no library root: pass --root DIR or set LIBRARY_ROOT", file=sys.stderr)
        return 2
    try:
        lib = Library(root)
    except LibraryError as exc:
        print(f"cli.py: {exc}", file=sys.stderr)
        return 2
    try:
        if a.command == "search":
            print(lib.search(" ".join(a.words), a.max_results))
        elif a.command == "read":
            print(lib.read(a.page))
        elif a.command == "index":
            print(lib.index())
        elif a.command == "log":
            print(lib.log(a.n))
        elif a.command == "query":
            print(lib.query(" ".join(a.words)))
        elif a.command == "inject":
            print(json.dumps({"context": lib.suggest(" ".join(a.words))}, ensure_ascii=False))
    except LibraryError as exc:
        print(f"cli.py: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
