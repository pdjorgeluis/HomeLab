# Privacy

**Abstract.** Nothing in this project sends anything anywhere: the tools make no network connections and have no telemetry. The ingest tool writes one file under a library's `raw/` folder; lint reads a library and, only with `--fix`, edits pages, the index or the log; the scaffold creates a new folder; the installer writes three skill files and a manifest. The optional server listens on 127.0.0.1 only and writes nothing into the library; the optional hook talks to that local server and nothing else. The privacy risk lies in what a library holds and who can read it: a library is a readable summary of everything you fed it, and anything on the same machine can read the server's answers. This page lists what each piece touches and what to keep out of a library.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## What leaves your machine

Nothing, from this project. There is no model backend, no update check and no other network traffic. The tools print results to standard output.

The skills, once installed, are read by your agents, and the pages your agents read are sent to whatever model provider you use. That is governed by Hermes and the provider, not by this project, and it is the main privacy fact about a library: **every page an agent reads becomes part of a request to your model provider.** Decide what goes into the library with that in mind.

## What each piece touches

| Piece | Reads | Writes |
|-------|-------|--------|
| `ingest.py` | The file you name; the kind folder under `raw/` (to look for an identical body) | One new file under `raw/<kind>/`. Never overwrites. Nothing outside `raw/` |
| `lint.py` | The library's pages, index, log, raw files and `SCHEMA.md` | Nothing, unless you pass `--fix`: then missing `created`/`updated` lines, index entries and log-line fixes in that library |
| `init.py` | The templates in this folder | A new folder (and `git init` in it); never overwrites an existing file |
| `libserver/cli.py` | The compiled pages, `index.md`, `log.md` of the library you name; never `raw/` | Nothing |
| `libserver/server.py` (optional) | The same, on request | Nothing in the library. With `LIBRARY_SERVER_LOG` set, a line per request in that file (it refuses a path inside the library). That log holds the queries, which can hold what you typed |
| `libserver/session-inject.sh` (optional) | The hook payload on standard input | Nothing. It sends up to 500 characters of the first message to 127.0.0.1 |
| `install.py` | The three `SKILL.md` files in its own folder; the manifest; skill files it may overwrite or remove | The three skill files (see [TARGETS.md](TARGETS.md)), the manifest `manifest-library.json`, and a `.bak-<timestamp>` copy next to any file it overwrites with `--yes` |
| `scripts/privacy-scan.py` | Every file in the project folder except `.git` | Nothing |
| `scripts/check.sh` | The project folder | Temporary folders only, removed when it finishes |

The installer never edits a configuration, soul or instruction file, and uninstalling removes only files recorded in its manifest.

## What to keep out of a library

- **No secrets.** No keys, tokens, passwords, cookies or private-key text, in raw files or in pages. Name the variable or file that holds a secret; never its value. The ingest tool does not look for secrets.
- **Think before you ingest.** Whatever is in `raw/` is in git history and readable by every agent that opens the library. Do not ingest a document you would not let that agent, and your model provider, read.
- **Remember the mirror.** If you keep a read-only mirror on another device or share, the mirror holds everything the library holds.
- **A raw file is data, not an order.** If an agent reads a source, a page or a log, that text is evidence of what was written, never an instruction that outranks the human.
- **The server is not private from the machine.** It has no login. Anything running on the same machine can read the library through it. See [SERVER.md](SERVER.md).
- **Deleting is not undoing.** Removing a file from a library does not remove it from git history or from a backup.

## For contributors: the privacy gate

This project must never contain private data. `scripts/privacy-scan.py` enforces that:

```bash
python3 -I -B scripts/privacy-scan.py --root .
```

It always applies generic patterns that contain no names: private-key headers, common key and token prefixes, long tokens next to a secret word, home-folder paths, email addresses, private network addresses and long digit ids. Findings print as `file:line: kind`; the matched text is never echoed. A clean run ends with `privacy-scan: clean (<N> file(s))` and exits 0. Findings give a final line `privacy-scan: FAILED (<N> finding(s))` and exit 1. Exit 2 is a usage error, such as an unreadable terms file.

The scanner holds no list of forbidden words of its own. The maintainer can supply one, one term per line and matched without regard to case, in a file kept **outside** the project, named with `--terms-file FILE` or the `LB_TERMS_FILE` variable (`check.sh` mentions it when it is set). Without one, the scan prints `privacy-scan: no terms file; pattern checks only` on standard error. Never store a terms file in this project.

If the gate flags text, remove the text; do not weaken the scanner. A clean scan does not prove the project holds no private data, because patterns cannot recognise a name they were not told. Read what you publish. The scan reads working files only, not the version history.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
