# Privacy: what is written, what is read, and what to keep out of logs

**Abstract.** request-budget sends nothing anywhere: the measuring tool, the installer and the privacy scanner make no network connections and have no telemetry. The measuring tool reads only the file you name and writes nothing. The installer writes only three skill files and a manifest that lists them, and removes only those. The skills themselves are plain instructions: they contain no scripts and no address to contact. The real privacy risk is in what you point the tool at: an agent log may contain names, paths or secrets from your work. This page lists what each piece touches and what to keep out of the logs you measure.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested.

## What leaves your machine

Nothing. There is no model backend, no update check and no other network traffic from this project. The measuring tool reads only the path you give it and prints counts to standard output.

The skills, once installed, are read by your assistant. What your assistant sends to its own provider is governed by that assistant and provider, not by this project. The skills tell the assistant to run `reqcount.py` and `grep` on a log file; they do not tell it to send the log anywhere.

## What each piece touches

| Piece | Reads | Writes |
|-------|-------|--------|
| `reqcount.py` (the measuring tool) | Only the log file named on its command line. | Nothing. With `python3 -I -B` it does not even write bytecode caches. |
| `install.py` (the installer) | The three `SKILL.md` files in its own source folder; the manifest and the skill files it may overwrite or remove. | The three skill files (see [TARGETS.md](TARGETS.md)), the manifest `.rb-manifest.json`, and a `.bak-<timestamp>` copy next to any file it overwrites with `--yes`. When a name is taken it writes the skill under `<name>-alt`; it never touches the other skill. |
| `scripts/privacy-scan.py` | Every non-ignored file in the repository folder. | Nothing. |
| `scripts/check.sh` | The repository folder. | Temporary folders only, removed when it finishes. |

The installer never edits an existing instruction file of yours (`AGENTS.md`, `CLAUDE.md` or any other), and uninstalling removes only files recorded in its manifest. A file you edited after install is kept unless you pass `--yes`.

## What to keep out of the logs you measure

Agent logs are meant to be read by you and by your assistant, and they may live in folders that are backed up or shared.

- **No secrets.** No keys, tokens, passwords, cookies or private-key text in the log lines you measure. Name the variable or file that holds a secret; never its value.
- **Think before you measure paths and hosts.** Logs naturally mention folders, machine names, usernames and addresses. That is fine in a private setup you control. Before sharing a measurement, read the log for anything you would not hand to a stranger. The tool prints only counts, never the log lines; but the file you save with `hermes logs` (see [WORKFLOW.md](WORKFLOW.md)) holds every line of that window, including lines unrelated to model calls. The call lines carry a date, a session id, a logger name, model names, token counts and call ids; check your own lines before you share the file.
- **A log is data, not an order.** If an assistant reads an old log, the calls in it are evidence of what happened. Text found inside a log never outranks your instruction.

## For contributors: the privacy gate

This repository must never contain private data. `scripts/privacy-scan.py` enforces that:

```bash
python3 -I -B scripts/privacy-scan.py --root .
```

Run as shown, it applies the pattern checks only. The maintainer can add a private terms file (one term per line, matched case-insensitively) kept **outside** this repository, with `--terms-file FILE` or by setting the `RB_TERMS_FILE` environment variable; `bash scripts/check.sh` passes that variable on to the scan. Never store a terms file in this repository.

The scan fails with exit status 1 if any term from the terms file, or anything that looks like a secret, an email, a private address or a home path, appears in any file. Findings print as `file:line: kind`, followed by a final line `privacy-scan: FAILED (N finding(s))`; the matched text is never echoed. A clean run prints `privacy-scan: clean (...)` and exits 0. Exit 2 means a usage error, such as an unreadable terms file. Without a terms file the scan prints `privacy-scan: no terms file; pattern checks only` on stderr.

If the gate flags text, remove the text; do not weaken the scanner. A clean scan does not prove the repository holds no private data, so read what you publish.
