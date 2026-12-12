# Installing request-budget (for people)

**Abstract.** You do not have to install anything to use the method or the measuring tool: read the habits in the [README](../README.md) and run the tool from this folder. Installing is for people who want their assistant to have the three skills (`request-budget`, `request-budget-claude`, `request-budget-capped-tier`) so it can load them itself. Run `python3 install.py --target hermes`, read the manifest it prints, and you are done. The installer can preview what it will do, installs under a different name if a skill of the same name is already there, and can undo itself. It needs only Python 3.10 or newer.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested. (If an AI agent is installing for you, send it to [AGENT-INSTALL.md](AGENT-INSTALL.md).)

## Before you start

- **Python 3.10 or newer.** Check with `python3 --version`. (It was developed and run on 3.14; older versions are untested.)
- **A Unix-like system.** The tests and the installer were run on Linux only; Windows is untested.
- **Nothing else.** There are no packages to install, and no network access is needed after you have the code.

## 1. Get the code

```bash
cd /path/to/request-budget
```

(Or download the folder and `cd` into it.) You run the installer from this folder. **Keep the folder**: the installer copies only the three skills, so the measuring tool (`tools/request-budget/reqcount.py`) and the worked example stay here and are run from here.

Optional but recommended: run every check once.

```bash
bash scripts/check.sh
```

It prints a heading per step and ends with `ALL CHECKS PASSED`.

## 2. Preview, then install

See what would be written, without writing anything:

```bash
python3 install.py --target hermes --dry-run
```

Then install:

```bash
python3 install.py --target hermes
```

The options:

| Option | Meaning |
|--------|---------|
| `--target NAME` | Which assistant to prepare: `hermes`, `claude-code`, `codex`, `opencode` or `generic` (the default). |
| `--prefix DIR` | Put everything under DIR instead of your home folder. DIR is created if it does not exist. Good for a trial. |
| `--dry-run` | Print what would happen; write nothing. |
| `--yes` | Allow overwriting a file that exists and differs, after backing it up. Skips the name fallback (below). |
| `--uninstall` | Remove what a previous install recorded. |

### What gets written

- Three files, one per skill: `<skills folder>/<name>/SKILL.md`, where the skills folder depends on the target (table below).
- `.rb-manifest.json`, the list of everything the installer wrote, and the name each skill was installed under. Uninstall uses it. Without `--prefix` it is in `$XDG_DATA_HOME/request-budget`, which is `~/.local/share/request-budget` unless you have set `XDG_DATA_HOME`. With `--prefix DIR` it is in DIR, and the skills go under DIR too.

The installer prints one line per skill (`SKILL`), then `WRITE`, `UNCHANGED`, `SKIP` or `OVERWRITE` for its file, and ends with a line such as `manifest: 3 file(s) recorded under <folder>` (a dry run says `planned`), followed by one line per skill naming what it was installed as.

### Targets

| Target | Skills go to (home-relative) | Tested by us |
|--------|------------------------------|--------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | **yes** |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | untested |
| `codex` | `.codex/request-budget/<name>/SKILL.md` | untested |
| `opencode` | `.config/opencode/request-budget/<name>/SKILL.md` | untested |
| `generic` | `request-budget/<name>/SKILL.md` | untested |

With `--prefix DIR`, replace `~` with DIR. **Only Hermes has been tested.** Codex and OpenCode have no skill folder that I verified, so for those two the files are copied to a folder of this project's own naming for you to copy from; they do not load them by themselves. What was checked and what was not is in [TARGETS.md](TARGETS.md).

### If a skill name is already taken

Suppose you already have a different skill called `request-budget`. The installer does not overwrite it. It prints a `COLLIDE` line and a notice, installs that skill as `request-budget-alt` instead (the other two skills are not affected unless they collide too), and records the name used in the manifest. I ran this against a trial folder; the output was:

```text
COLLIDE   <folder>/.hermes/skills/request-budget/SKILL.md (exists and differs; use --yes to overwrite)
NAME COLLISION: 'request-budget' exists; using fallback 'request-budget-alt'
SKILL     request-budget-alt -> <folder>/.hermes/skills/request-budget-alt/SKILL.md
```

Two limits. First, the installer copies each `SKILL.md` unchanged, so the `-alt` copy still says `name: request-budget` inside. If your assistant lists two skills with that name, edit the `name:` line in the `-alt` copy to `request-budget-alt`. I did not test how Hermes behaves in that case. Second, the fallback applies only to a file the installer did not install itself. If you edited a skill this installer put there earlier, the run prints `SKIP`, leaves your file alone, and still exits 0; add `--yes` to replace it (a backup is kept).

## 3. Check that it works

Run the measuring tool on the worked example:

```bash
python3 -I -B tools/request-budget/reqcount.py examples/reqcount-sessions.log
```

It prints one line per session and ends with `RESULT: OK`. The second example, `examples/real-format.log`, has the shape of a real Hermes log (two interleaved sessions); its three output lines are shown in [WORKFLOW.md](WORKFLOW.md) Part 3. Then check that the skills are in place (Hermes):

```bash
find ~/.hermes/skills -path '*request-budget*' -name SKILL.md
```

It prints one path per installed skill (three, or more if you had others of a similar name). If you installed under `--prefix DIR`, look under `DIR/.hermes/skills` instead.

## 4. Start measuring your own work

The tool reads a Hermes `agent.log` as it is: each call line has a date, a level, a bracketed session id and a logger name before `API call #N:`, and the tool separates the interleaved sessions by the bracketed id. See "Measuring a Hermes log" in [WORKFLOW.md](WORKFLOW.md); in short, save a window of the log to a file and point the tool at it:

```bash
hermes logs -n 20000 > agent-window.log
python3 -I -B tools/request-budget/reqcount.py agent-window.log
```

Read the per-session summary. Sessions with high input and a low cache-read share are the ones to adjust first.

## Installing twice, upgrading

Running the installer again is safe. Identical files are reported `UNCHANGED`. A file that differs and that the installer wrote earlier is **skipped** unless you pass `--yes`, in which case the old file is first moved to `<file>.bak-<timestamp>`. Upgrade by updating your copy of the code, then running the installer again with `--yes`.

## Uninstalling

```bash
python3 install.py --uninstall
```

(Add `--prefix DIR` if you used one.) Only files recorded in the manifest are removed, and a file you edited since install is kept, with a note, unless you add `--yes`. A skill that was never installed by this tool, such as the one that caused a name collision, is not touched. Directories the installer created are removed if they are empty. Any `.bak-` copies are never removed; if you overwrote a file with `--yes`, its `.bak-` copy stays behind.

## Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `SKIP ... exists and differs` | You edited a skill this installer wrote earlier. Look at it, then re-run with `--yes` if you want it replaced (a backup is kept). The exit status is still 0, so read the lines. |
| `NAME COLLISION ... using fallback` | A different skill already has that name. See "If a skill name is already taken" above. |
| `install.py: missing source file ...` | You are not in the request-budget folder, or a source file is missing. |
| `privacy-scan: FAILED ...` | A file contains a forbidden pattern; remove the text, do not weaken the scanner. |
