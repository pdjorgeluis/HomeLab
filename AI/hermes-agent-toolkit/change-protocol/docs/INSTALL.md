# Installing change-protocol (for people)

**Abstract.** You do not have to install anything to use the method: the
checker runs straight from the folder. Installing is for people who want the
checker, the templates and the example in a fixed place, and a skill their
agent can load. Run `python3 install.py --target hermes`, look at the manifest
it prints, and you are done. The installer can preview what it will do and can
undo itself. It needs only Python 3.10 or newer.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. (If an AI agent is installing for you, send it to [AGENT-INSTALL.md](AGENT-INSTALL.md).)

## Before you start

- **Python 3.10 or newer.** Check with `python3 --version`. (It was developed
  and run on 3.14; older versions are untested.)
- **A Unix-like system.** Windows is not supported: the installer prints a
  message and exits.
- **git**, to get the code and, later, to keep your own change records.
- **Nothing else.** There are no packages to install, and no network access is
  needed after you have the code.

## 1. Get the code

```
git clone https://github.com/pdjorgeluis/HomeLab.git
cd HomeLab/AI/hermes-agent-toolkit/change-protocol
```

(Or download the folder and `cd` into it.) You run the installer from this
folder. The folder can be deleted afterwards; the installed copy is
self-contained.

Optional but recommended: run every check once.

```
bash scripts/check.sh
```

It prints a heading per step and ends with `ALL CHECKS PASSED`.

## 2. Preview, then install

See what would be written, without writing anything:

```
python3 install.py --target hermes --dry-run
```

Then install:

```
python3 install.py --target hermes
```

The options:

| Option | Meaning |
|--------|---------|
| `--target NAME` | Which assistant to prepare: `hermes`, `claude-code`, `codex`, `opencode` or `generic` (the default). |
| `--prefix DIR` | Install under DIR instead of the default. DIR is created if it does not exist. |
| `--dry-run` | Print what would happen; write nothing. |
| `--yes` | Allow overwriting a file that exists and differs, after backing it up. |
| `--uninstall` | Remove what a previous install recorded. |

Without `--prefix`, the tools go to `$XDG_DATA_HOME/change-protocol`, which is
`~/.local/share/change-protocol` unless you have set `XDG_DATA_HOME`. With
`--prefix`, the target's own file (below) is written under the prefix too,
which makes a trial install easy to throw away.

### What gets written

- `LICENSE` and `NOTICE.md`.
- The checker, `tools/changeprotocol/chgcheck.py`, and the two templates in
  `tools/changeprotocol/templates/`.
- The worked example, `tools/changeprotocol/example/`: one changelog and two
  runbooks.
- One target file, per the table below. For the skill targets the installer
  fills in the install folder's path inside the skill, so your assistant knows
  where the checker is.
- `.cp-manifest.json`, the list of everything the installer wrote. Uninstall
  uses it.

The installer prints one line per file (`WRITE`, `UNCHANGED`, `SKIP` or
`OVERWRITE`) and ends with a line such as
`manifest: 9 file(s) recorded under <folder>` (a dry run says `planned`
instead of `recorded`).

### Targets

| Target | Writes (default) | Kind |
|--------|------------------|------|
| `hermes` | `~/.hermes/skills/change-protocol/SKILL.md` | a skill |
| `claude-code` | `~/.claude/skills/change-protocol/SKILL.md` | a skill |
| `codex` | `~/.codex/change-protocol.md` | a snippet for you to include |
| `opencode` | `~/.config/opencode/change-protocol.md` | a snippet for you to include |
| `generic` | `change-protocol-AGENTS.md` in your home directory | a snippet for you to include |

With `--prefix DIR`, replace `~` with DIR. A *skill* is a folder with a
`SKILL.md` that the assistant reads by itself. A *snippet* is a short file you
copy lines from into your own instruction file (`AGENTS.md` or equivalent):
the installer never edits an existing instruction file.

**Only Hermes has been tested.** The other locations follow each vendor's
documented conventions as we read them, and are untested. What was checked and
what was not is recorded in [TARGETS.md](TARGETS.md).

## 3. Check that it works

Let `ROOT` be your install folder (the default is shown). Run the checker on
the worked example:

```
ROOT=~/.local/share/change-protocol
python3 -I -B "$ROOT/tools/changeprotocol/chgcheck.py" --kind changelog "$ROOT/tools/changeprotocol/example/CHANGELOG.md"
```

It prints `PASS` followed by the path and `RESULT: OK`. Then confirm it refuses
an unfilled template, which is the other half of the proof that it checks
something:

```
python3 -I -B "$ROOT/tools/changeprotocol/chgcheck.py" --kind entry "$ROOT/tools/changeprotocol/templates/changelog-entry.md"
```

This prints several `FAIL` lines and `RESULT: INVALID`, and exits with status 1.

For the `hermes` target, you can also ask Hermes to list its skills:

```
hermes skills list
```

The table should include a row for `change-protocol`, with source `local` and
status `enabled`. See [TARGETS.md](TARGETS.md) for what was run.

## 4. Start recording your own changes

The method needs three things: a git repository for your setup, a
`CHANGELOG.md` and a `runbooks/` folder. If you have none yet:

```
mkdir -p ~/agent-setup/runbooks
git -C ~/agent-setup init
```

Copy the entry template to the top of your changelog, fill it in, and check it
as shown in [WORKFLOW.md](WORKFLOW.md). With the skill installed, you can ask
your agent to follow the change-protocol skill and it will walk the same
steps. (Hermes's documentation says an installed skill is also available as a
slash command named after it; we have not run that.)

## Installing twice, upgrading

Running the installer again is safe. Identical files are reported `UNCHANGED`.
A file that differs is **skipped** (and the installer exits 1) unless you pass
`--yes`, in which case the old file is first moved to
`<file>.bak-<timestamp>`. Upgrade by updating your copy of the code, then
running the installer again with `--yes`.

## Uninstalling

```
python3 install.py --uninstall
```

(Add `--prefix DIR` if you used one.) Only files recorded in the manifest are
removed, and a file you edited since install is kept, with a note, unless you
add `--yes`. Directories the installer created are removed if they are empty.
Your own changelog, your runbooks and any `.bak-` copies are never touched; if
you overwrote a file with `--yes`, its `.bak-` copy stays behind, so the install
folder is not empty until you delete it. Python's bytecode caches under the
installed folders are removed too. `--uninstall --dry-run` shows what would be
removed.

## Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `SKIP ... exists and differs` and exit 1 | An older or edited copy is in place. Look at it, then re-run with `--yes` if you want it replaced (a backup is kept). |
| `install.py: Windows is not supported` | Use a Unix-like system, or WSL. |
| `install.py: unreadable manifest ...; refusing to touch anything` | The manifest file is damaged. Look at it, fix or move it aside by hand, then try again. |
| `KEEP ... (modified since install; use --yes to remove)` on uninstall | You edited an installed file. Keep it, or add `--yes` to remove it too. |
| `chgcheck: ...: no such file` and exit 2 | The path you gave does not exist. |
| `FAIL ...` lines from the checker | Each line names a rule; [WORKFLOW.md](WORKFLOW.md) lists what every rule means. |
