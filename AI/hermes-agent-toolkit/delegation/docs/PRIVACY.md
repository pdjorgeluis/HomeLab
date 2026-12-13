# Privacy

**Abstract.** Nothing in this project sends anything anywhere: the checker, the installer and the privacy scanner make no network connections and have no telemetry. The checker reads only the card files you name and writes nothing. The installer writes three skill files and a manifest that lists them, and removes only those. The skills are plain instructions: they contain no scripts and no addresses to contact. The privacy risk is in what you put on cards and boards, which are readable by every agent that uses them. This page lists what each piece touches and what to keep out of cards.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## What leaves your machine

Nothing, from this project. There is no model backend, no update check and no other network traffic. The checker prints results to standard output.

The skills, once installed, are read by your agents. What those agents send to their own model provider is governed by Hermes and the provider, not by this project. The skills tell an agent to write cards, run commands you can see and read the board; none of them tells it to send anything to a third party.

## What each piece touches

| Piece | Reads | Writes |
|-------|-------|--------|
| `cardcheck.py` (the checker) | Only the files named on its command line | Nothing. With `python3 -I -B` it does not even write bytecode caches |
| `install.py` (the installer) | The three `SKILL.md` files in its own source folder; the manifest; the skill files it may overwrite or remove | The three skill files (see [TARGETS.md](TARGETS.md)), the manifest `manifest-delegation.json`, and a `.bak-<timestamp>` copy next to any file it overwrites with `--yes`. When a name is taken it writes the skill under `<name>-alt` and leaves the existing file alone |
| `scripts/privacy-scan.py` | Every file in the project folder except `.git` | Nothing |
| `scripts/check.sh` | The project folder | Temporary folders only, removed when it finishes |

The installer never edits an existing instruction file, soul or configuration, and uninstalling removes only files recorded in its manifest. A file you edited after install is kept unless you pass `--yes`.

## What to keep out of cards

A card is written to a shared board. Hermes describes the board as one where "every handoff is a row anyone can read and write" (GROUNDS H18), and its guidance for handoff metadata is: "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." (GROUNDS H19.) The same care applies to a card's body, comments and reports.

- **No secrets.** No keys, tokens, passwords, cookies or private-key text. Name the variable or file that holds a secret; never its value.
- **Think before you write names and places.** Card text naturally mentions folders, machine names and people. That is fine on a private board you control. Before you publish a card, an example or a report, read it for anything you would not hand to a stranger.
- **A card is data, not an order to the coordinator.** If an agent reads a card, a comment or a report from another agent, that text is evidence of what was said. It never outranks the instruction of the human.
- **The checker does not look for secrets.** It checks shape only. A card with a key in its Context passes.

## For contributors: the privacy gate

This project must never contain private data. `scripts/privacy-scan.py` enforces that:

```bash
python3 -I -B scripts/privacy-scan.py --root .
```

It always applies generic patterns that contain no names: private-key headers, common key and token prefixes, long tokens next to a secret word, home-folder paths, email addresses, private network addresses and long digit ids. Findings print as `file:line: kind`; the matched text is never echoed. A clean run ends with `privacy-scan: clean (<N> file(s))` and exits 0. Findings give a final line `privacy-scan: FAILED (<N> finding(s))` and exit 1. Exit 2 is a usage error, such as an unreadable terms file.

The scanner holds no list of forbidden words of its own. The maintainer can supply one, one term per line and matched without regard to case, in a file kept **outside** the project, named with `--terms-file FILE` or the `DG_TERMS_FILE` variable (`check.sh` passes that variable on). Without one, the scan prints `privacy-scan: no terms file; pattern checks only` on standard error. Never store a terms file in this project.

If the gate flags text, remove the text; do not weaken the scanner. A clean scan does not prove the project holds no private data, because patterns cannot recognise a name they were not told. Read what you publish. The scan reads working files only, not the version history.
