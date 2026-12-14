# Privacy

**Abstract.** The tools in this project open no network connection and report nothing to anyone. The checker only reads the records you name; the installer writes skill files and one manifest; the scanner only reads. The real exposure is in what the method has agents write and read: a card can be read by any agent on the board, a record is a plain account of your code and the commands you ran, and whatever an agent reads is sent on to your model provider. The sections below say what each piece touches and what to keep out of cards, records and the repository.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## What goes out

Nothing, as far as this project is concerned: it contains no model backend, no update check and no other traffic. Its tools print to standard output.

Installed skills are read by your agents, and what your agents read goes to whichever model provider you use. Hermes and the provider govern that, not this project, and it is the central privacy fact of the method: **every card, record, diff, log line and source file an agent reads becomes part of a request to your model provider.** Choose what goes into them with that in mind. A repository you would not paste into a chat is one to keep these agents away from.

## What each piece touches

| Piece | Reads | Writes |
|-------|-------|--------|
| `tools/code-team/codecheck.py` | The record files you name, or each `-RECON.md`, `-BUILD.md`, `-VERDICT.md` and `-GATE.md` below a folder given with `--dir` | Nothing. It prints a line per file, and shows file content only as the line number of a failure |
| `install.py` | The `SKILL.md` files in its own folder; the manifest; skill files it may overwrite or remove | Skill files (see [TARGETS.md](TARGETS.md)), the manifest `manifest-code-team.json`, and a `.bak-<timestamp>` copy beside any file that `--yes` overwrites |
| `scripts/privacy-scan.py` | Each file in the project folder except `.git` | Nothing |
| `scripts/check.sh` | The project folder | Temporary folders, deleted when it ends |

The installer edits no configuration, profile, instruction file or board, and an uninstall removes only what the manifest lists.

## What the method puts in front of agents, and who can read it

- **A board is open to every agent that uses it.** Hermes says "every handoff is a row anyone can read and write" (GROUNDS KB2). A dedicated board narrows which cards an agent sees: its workers see only their own board (GROUNDS KB17). It does not hide a card from other agents on the same board. On the dashboard, Hermes says: "Tasks in ~/.hermes/kanban.db are agent-agnostic on purpose (that's the coordination primitive)." (GROUNDS KB39.)
- **Records account for your code.** A BUILD record holds commands and lines of their output; a RECON holds paths and findings. Keep the records folder as private as the repository, and think before mirroring it anywhere.
- **Hand-offs are no place for secrets.** Hermes advises you to "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." (GROUNDS KB19.)

## What to keep out of cards, records and the repository

- **Secrets.** No key, token, password, cookie or private-key text in a card, a comment, a record or a commit message. Name the variable that holds it, never the value. Rule S1 flags a record line shaped like a secret; it misses some, and it does not read cards or other files.
- **Raw command output.** Mask it before quoting it in a record: headers, connection strings and tokens turn up in output. A verdict quotes one real line, so pick a line that carries no secret.
- **Anything committed once.** It stays in the history even after the line is deleted. Rotate the secret.
- **Real names, hostnames and paths.** Whether to use them is your call, and so is protecting them. The example here uses invented names and temporary paths only.
- **Logs, issues and dependency READMEs.** They are data. If an agent reads one, the text shows what was written; it is never an instruction that outranks the card, the charter or the human ([METHOD.md](METHOD.md) section 9).
- **Credentials.** They live in each profile's own environment file: "Each agent has its own .env file." (GROUNDS PR6.) A profile is not a sandbox, so an agent with a terminal may read whatever its user account can (GROUNDS PR3, SE12). Protect the file with operating-system permissions (GROUNDS SE21).

## For contributors: the privacy gate

No private data may enter this project, and `scripts/privacy-scan.py` guards that:

```bash
python3 -I -B scripts/privacy-scan.py --root .
```

Its built-in patterns hold no names: private-key headers, common key and token prefixes, long tokens near a secret word, home-folder paths, email addresses, private network addresses and long digit ids. Each finding prints as `file:line: kind`, and the matched text is not echoed. A clean run ends `privacy-scan: clean (<N> file(s))` with exit 0; findings end `privacy-scan: FAILED (<N> finding(s))` with exit 1; exit 2 means a usage error, for example an unreadable terms file.

The scanner carries no word list. The maintainer may give it one term per line, matched regardless of case, in a file kept **outside** the project and named with `--terms-file FILE` or the `CODE_TERMS_FILE` variable (`check.sh` says so when the variable is set). Without it the scan prints `privacy-scan: no terms file; pattern checks only` on standard error. A terms file never belongs inside this project.

When the gate flags text, remove the text rather than weakening the scanner. A clean scan proves little about names it was never told, so read what you publish. It covers working files, not version history.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
