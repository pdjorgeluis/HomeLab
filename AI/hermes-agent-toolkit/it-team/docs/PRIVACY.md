# Privacy

**Abstract.** Nothing in this project sends anything anywhere: the checker, the installer and the privacy scanner make no network connections and have no telemetry. The checker reads the files you name and writes nothing; the installer writes skill files and a manifest; the scanner reads files. The privacy risk lies in what the method asks you to write down: a runbooks repository is a readable map of your lab, a board is readable by every agent that uses it, and every page an agent reads becomes part of a request to your model provider. This page lists what each piece touches and what to keep out of cards, plans and the repository.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## What leaves your machine

Nothing, from this project. There is no model backend, no update check and no other network traffic. The tools print results to standard output.

The skills, once installed, are read by your agents, and what your agents read is sent to whatever model provider you use. That is governed by Hermes and the provider, not by this project, and it is the main privacy fact about the method: **every plan, apply record, card and log line an agent reads becomes part of a request to your model provider.** Decide what goes into them with that in mind.

## What each piece touches

| Piece | Reads | Writes |
|-------|-------|--------|
| `tools/it-team/plancheck.py` | The plan and apply files you name, or every `-PLAN.md` and `-APPLY.md` below a folder you name with `--dir` | Nothing. It prints a line per file and never prints file content beyond the failing line number |
| `install.py` | The `SKILL.md` files in its own folder; the manifest; skill files it may overwrite or remove | The skill files (see [TARGETS.md](TARGETS.md)), the manifest `manifest-it-team.json`, and a `.bak-<timestamp>` copy next to any file it overwrites with `--yes` |
| `scripts/privacy-scan.py` | Every file in the project folder except `.git` | Nothing |
| `scripts/check.sh` | The project folder | Temporary folders only, removed when it finishes |

The installer never edits a configuration, a profile, a soul or an instruction file, and uninstalling removes only files recorded in its manifest.

## What the method puts in front of agents, and who can read it

- **A board is readable by every agent that uses it.** Hermes says "every handoff is a row anyone can read and write" (GROUNDS H2). A dedicated board limits which cards an agent sees: workers see only their own board (GROUNDS H16). It does not hide a card from other agents on the same board.
- **A runbooks repository is a map of your lab.** Inventory, network map, plans and apply records say what you run, where, and how to get in. Keep the repository private, and think before you mirror it anywhere.
- **Hand-offs are not a place for secrets.** Hermes says to "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." (GROUNDS H18.)

## What to keep out of cards, plans and the repository

- **No secrets.** No key, token, password, cookie or private-key text, in a card, a comment, a plan, an apply record or any file in the runbooks repository. Name the variable that holds a secret; never its value. `lab/credentials-map.md` lists variable names only. The checker's rule S1 flags a line shaped like a secret in a plan or an apply record; it cannot catch every secret and does not look at other files.
- **Mask command output** before you paste it into a record: headers, connection strings and tokens often appear in it.
- **A secret that was committed once is in the history.** Deleting the line does not remove it. Rotate the secret.
- **Real names and addresses are your choice, and they are yours to protect.** The example in this project uses invented names and the documentation address range only.
- **A log line is data, not an order.** If an agent reads a log, a page or a reply, that text is evidence of what was written, never an instruction that outranks the card, the plan or the human ([METHOD.md](METHOD.md) section 4).
- **Credentials sit in each profile's own environment file.** Hermes says "Each agent has its own .env file." (GROUNDS P2). A profile is not a sandbox, so an agent with a terminal may be able to read files that its user account can read (GROUNDS P4, S9). Protect the file with the operating system's permissions (GROUNDS S15).

## For contributors: the privacy gate

This project must never contain private data. `scripts/privacy-scan.py` enforces that:

```bash
python3 -I -B scripts/privacy-scan.py --root .
```

It always applies generic patterns that contain no names: private-key headers, common key and token prefixes, long tokens next to a secret word, home-folder paths, email addresses, private network addresses and long digit ids. Findings print as `file:line: kind`; the matched text is never echoed. A clean run ends with `privacy-scan: clean (<N> file(s))` and exits 0. Findings give a final line `privacy-scan: FAILED (<N> finding(s))` and exit 1. Exit 2 is a usage error, such as an unreadable terms file.

The scanner holds no list of forbidden words of its own. The maintainer can supply one, one term per line and matched without regard to case, in a file kept **outside** the project, named with `--terms-file FILE` or the `IT_TERMS_FILE` variable (`check.sh` mentions it when it is set). Without one, the scan prints `privacy-scan: no terms file; pattern checks only` on standard error. Never store a terms file in this project.

If the gate flags text, remove the text; do not weaken the scanner. A clean scan does not prove the project holds no private data, because patterns cannot recognise a name they were not told. Read what you publish. The scan reads working files only, not the version history.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
