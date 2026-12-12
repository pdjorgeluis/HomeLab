# change-protocol

A small method, a checker and an installable skill for changing an AI agent's
setup without losing track of what you did. Built with the Python standard
library only.

**Abstract.** Every change to an agent setup becomes one git commit, one dated
changelog entry and, when the change touches a system, one rollback runbook.
This project explains the method, ships templates and a fictional worked
example, and includes a checker that confirms your records have the right
shape. An installer can also place the method as a skill that your agent loads
by itself. The checker looks at shape only: it never judges whether a command
is real, safe or true.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. See [docs/TARGETS.md](docs/TARGETS.md) for exactly what that means.

## The method in five rules

1. **One change, one atomic git commit.** The message says what and why. Commit
   only your own files.
2. **One dated changelog entry per change,** newest first, in the same commit,
   with five fields: *What, Why, Scope, Verification, Undo*. Verification holds
   only checks that really ran, with their real results.
3. **A rollback runbook for every change that touches a system:** numbered
   steps, one command per step, runnable as written with no decisions. Prefer
   stopping or disabling over deleting.
4. **Look before you leap.** Dry-run anything risky. Ask a human before a
   destructive step. Rehearse the rollback once when you can.
5. **Records are evidence.** Never record a change that did not happen. Correct
   a mistake with a *new* entry; do not rewrite the old one.

The minimal structure it proposes is just three things: a git repository for
your setup, a `CHANGELOG.md` and a `runbooks/` folder. The reasoning, with a
walk-through of the worked example, is in [docs/WORKFLOW.md](docs/WORKFLOW.md).

## What a record looks like

A changelog entry:

```
## 2026-03-09 - Make replies more detailed
- **What:** Changed `reply_length` from `short` to `detailed` in `prefs.yaml`.
- **Why:** The five-bullet summaries left out the reasons behind each point.
- **Scope:** That one line of `prefs.yaml`. No skill and no other setting changed.
- **Verification:** `grep -n '^reply_length' ~/agent-setup/prefs.yaml` printed `3:reply_length: detailed`.
- **Undo:** `runbooks/prefs-reply-length.md`
```

and the rollback runbook it points to:

````
# Roll back: reply_length set to detailed

## Steps

1. Put the earlier value back.

   ```
   sed -i 's/^reply_length: detailed$/reply_length: short/' ~/agent-setup/prefs.yaml
   ```

## Confirm

Run `grep -n '^reply_length' ~/agent-setup/prefs.yaml`. It prints `3:reply_length: short`.
````

Both are from the fictional example in
[tools/changeprotocol/example/](tools/changeprotocol/example/CHANGELOG.md).

## Requirements

- A Unix-like system (developed and run on Linux). Windows is not supported;
  the installer says so and exits.
- Python 3.10 or newer. It was developed and run on Python 3.14; the check
  script needs 3.10 (it uses `sys.stdlib_module_names`), and older versions
  are untested.
- `git`, for your own change records and for the privacy scan's history check.
- No packages to install and no network access.

## Quick start

```
git clone https://github.com/pdjorgeluis/HomeLab.git
cd HomeLab/AI/hermes-agent-toolkit/change-protocol
bash scripts/check.sh
```

The last line of the check script's output is `ALL CHECKS PASSED`. When this folder sits inside a larger git repository, step 5 scans this project's files only, because the outer repository's history is not part of the project. Try the
checker on the worked example, and see it refuse an unfilled template:

```
python3 -I -B tools/changeprotocol/chgcheck.py --kind changelog tools/changeprotocol/example/CHANGELOG.md
python3 -I -B tools/changeprotocol/chgcheck.py --kind entry tools/changeprotocol/templates/changelog-entry.md
```

The first prints `PASS ...` and `RESULT: OK`. The second prints `FAIL` lines and
`RESULT: INVALID`, because the template is deliberately unfilled.

To install the skill and the tools, preview first, then install:

```
python3 install.py --target hermes --dry-run
python3 install.py --target hermes
```

`--target` takes `hermes`, `claude-code`, `codex`, `opencode` or `generic`
(the default). The installer copies the checker, the templates, the worked
example and the licence; writes the skill (or, for some targets, an
instruction snippet); prints a manifest of every file it wrote; never overwrites
a changed file without `--yes` (and then keeps a `.bak-<timestamp>` copy); and
undoes itself with `--uninstall`. Full steps: [docs/INSTALL.md](docs/INSTALL.md).
If an AI agent is doing the installing, point it at
[docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md).

## The checker, in brief

```
python3 -I -B tools/changeprotocol/chgcheck.py --kind {entry|runbook|changelog} PATH [PATH ...]
```

| Kind | Checks |
|------|--------|
| `entry` | a file holding exactly one entry: heading `## YYYY-MM-DD - title` with a real date, and the five fields, each present once and non-empty; Undo is a `runbooks/*.md` path or a numbered step with a backticked command |
| `changelog` | one or more entries, newest first; any other `## ` heading is a failure |
| `runbook` | a `# ` title, non-empty `## Steps` and `## Confirm`; steps numbered 1, 2, 3 in order; each step has one fenced block holding one command line, with no `&&`, `\|\|` or unquoted `;` |

| Exit code | Meaning |
|-----------|---------|
| 0 | every file valid |
| 1 | at least one file invalid (an empty file counts as invalid) |
| 2 | bad usage or unreadable input (no path, a missing path, a directory, not UTF-8) |

Output is `PASS <path>` or `FAIL <path>:<line>: <RULE>: <message>` per problem,
then a final `RESULT: OK` or `RESULT: INVALID`. The rule identifiers (E1 to E4,
C1, C2, R1 to R5) are explained in [docs/WORKFLOW.md](docs/WORKFLOW.md). The
checker writes nothing and reads only the files you name.

## Your data

Nothing leaves your machine. The checker, the installer and the privacy
scanner make no network connections, and nothing here sends telemetry. What the
installer writes, and what the scanner looks for, is in
[docs/PRIVACY.md](docs/PRIVACY.md). Do not put secrets in changelog entries or
runbooks: they are meant to be read, shared and committed.

## Documentation

| File | For |
|------|-----|
| [docs/INSTALL.md](docs/INSTALL.md) | people installing by hand |
| [docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md) | agents installing on a person's behalf |
| [docs/WORKFLOW.md](docs/WORKFLOW.md) | the method in full, the checker's rules, a walk-through of the example |
| [docs/TARGETS.md](docs/TARGETS.md) | one section per supported CLI, and what is tested |
| [docs/PRIVACY.md](docs/PRIVACY.md) | what is written where, and the privacy gate for contributors |
| [CHANGELOG.md](CHANGELOG.md) | what changed in this project, by version |
| [AGENTS.md](AGENTS.md) | contributors and agents working on this repository |

## Repository layout

```
install.py                          installer (target, prefix, dry run, uninstall)
tools/changeprotocol/chgcheck.py    the checker
tools/changeprotocol/SKILL.md       the skill the installer places for your agent
tools/changeprotocol/templates/     an unfilled entry and an unfilled runbook
tools/changeprotocol/example/       a fictional changelog and two runbooks that pass the checker
tools/changeprotocol/tests/         checker tests and their fixtures
tests/                              installer and privacy-scanner tests
scripts/check.sh                    runs every check
scripts/privacy-scan.py             privacy gate for contributors
docs/                               the guides listed above
```

Run everything with `bash scripts/check.sh`; it prints `ALL CHECKS PASSED` on
success. The tests are hermetic: no network, and `HOME` and the `XDG_*`
variables point at temporary folders, so your real home directory is not used.

## Licence and credits

MIT. See [LICENSE](LICENSE). The method draws on common engineering practice
(changelogs, runbooks, atomic commits); see [NOTICE.md](NOTICE.md) for what is
and is not borrowed.
