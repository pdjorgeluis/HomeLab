# Installing request-budget (for agents)

**Abstract.** You are an AI agent installing request-budget for a person. The installer places three skills (`request-budget`, `request-budget-claude`, `request-budget-capped-tier`), each in its own folder, and writes a manifest. Follow the numbered steps in order. Every step ends with a **Verify** command and the result you must see before moving on. If a result differs, stop and report it; do not improvise. Never write, print or ask to be told a secret.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested. Say so to the person when you report.

## Ground rules

- Ask the person; do not guess. You need two answers (step 2).
- Install only what they chose. Do not add targets they did not ask for.
- Do not use `--yes` unless the person has agreed to overwrite a differing file. `--yes` backs the old file up as `<file>.bak-<timestamp>` first.
- Do not edit the person's existing instruction files (`AGENTS.md`, `CLAUDE.md` or others). The installer never does either.
- Run the installed tool with `python3 -I -B`, as the steps below do. Without `-B`, Python leaves `__pycache__` files in the tree.
- The installer copies only the three skills. The measuring tool stays in the code folder; do not delete that folder.

## Steps

### 1. Check the environment

```bash
python3 --version
```

**Verify:** prints `Python 3.10` or a higher version (`Python 3.14.9`, for example). If the version is lower or the command is missing, stop: Python 3.10 or newer is required.

### 2. Ask the person two questions

1. Which target: `hermes`, `claude-code`, `codex`, `opencode` or `generic`?
2. Install into their home folder (the default), or under a `--prefix DIR` of their choice?

Remember: only `hermes` has been tested. Tell them if they pick another target.

**Verify:** you hold two explicit answers. Set shell variables for the rest (replace the values):

```bash
TARGET=hermes; PFX=""
```

If they chose a prefix, set `PFX="--prefix /their/folder"` and write the installer commands with `$PFX` unquoted, as the examples do, so the shell splits it into two words.

### 3. Be in the code folder

```bash
cd /path/to/request-budget && test -f install.py && test -d tools/request-budget/skills && echo REPO-OK
```

**Verify:** prints `REPO-OK`. If the folder is not on disk, get it from the location the person gives you, then repeat this step.

### 4. Run the project's own checks (recommended)

```bash
bash scripts/check.sh; echo "exit=$?"
```

**Verify:** the output ends with `ALL CHECKS PASSED` and `exit=0`. These checks use temporary folders and never touch the person's real home directory. If they fail, stop and report the first `FAILED:` line.

### 5. Dry run

```bash
python3 install.py --target "$TARGET" $PFX --dry-run; echo "exit=$?"
```

**Verify:** `exit=0`. The first line begins `request-budget install:`; each of the three skills prints a `SKILL` line and then a `WRITE`, `UNCHANGED` or `OVERWRITE` line; the last lines begin `manifest:` and then name each skill. Read the lines for these two signals, because the exit status stays 0 for both:

- `NAME COLLISION: '<name>' exists; using fallback '<name>-alt'`: a different skill already has that name. Tell the person. The installer will install ours as `<name>-alt`. That is safe and needs no `--yes`.
- `SKIP`: a file this installer wrote earlier was edited. Show the person the path and continue only if they approve `--yes`.

### 6. Install

```bash
python3 install.py --target "$TARGET" $PFX; echo "exit=$?"
```

Add `--yes` only if the person approved overwriting in step 5.

**Verify:** `exit=0`, and the output ends with three lines of the form `skill <name> -> <installed name>`. Keep that list: you will report it. Then confirm the manifest exists: it is `.rb-manifest.json` in `$XDG_DATA_HOME/request-budget` (`~/.local/share/request-budget` if the variable is unset), or in the prefix folder if one was used.

```bash
test -f "${XDG_DATA_HOME:-$HOME/.local/share}/request-budget/.rb-manifest.json" && echo MANIFEST-OK
```

prints `MANIFEST-OK` (use the prefix folder instead when `PFX` is set).

### 7. Check the tool runs

```bash
python3 -I -B tools/request-budget/reqcount.py examples/reqcount-sessions.log; echo "exit=$?"
```

**Verify:** prints one `SESSION` line per session and ends with `RESULT: OK`, and `exit=0`. Optionally run the same command on `examples/real-format.log` (a synthetic log in the real Hermes line shape, with two interleaved sessions); it prints two `SESSION` lines (the second begins `SESSION 2: calls=2 input=1100`), then `RESULT: OK`, and `exit=0`.

### 8. Check the three skill files

For each name in the list from step 6, confirm its `SKILL.md` exists. For `hermes` with no prefix the folder is `~/.hermes/skills/<installed name>/`:

```bash
test -f ~/.hermes/skills/request-budget/SKILL.md && echo SKILL-OK
```

**Verify:** prints `SKILL-OK` for each of the three (use the installed names, which end in `-alt` after a collision). With a prefix, look under `PREFIX/.hermes/skills/`. For `codex`, `opencode` and `generic` the files are copies for the person to use; those tools do not load them by themselves, so do not claim they are active.

If the installed name ended in `-alt`, tell the person that the file inside still says `name: request-budget` and that they may want to edit that line (see [INSTALL.md](INSTALL.md)).

### 9. Report

Tell the person, in plain terms: what you installed and where; the manifest file list; which of steps 4 to 8 passed and which you skipped; any `-alt` name; and that only Hermes has been tested, so their target, if different, is untested. Mention how to undo it (below). Do not report a skipped check as passed.

Then offer, without doing it unasked, to show them how to measure their own work (see [INSTALL.md](INSTALL.md) step 4).

## Undoing the install

```bash
python3 install.py --uninstall $PFX; echo "exit=$?"
```

**Verify:** `exit=0` and the manifest file is gone. Only files recorded in the manifest are removed; edited files are kept unless `--yes` is given. A skill that was there before and caused a name collision is not touched. A `.bak-` copy made by an earlier `--yes` overwrite is never removed.

## If something fails

Stop and report the exact command, its exit status and its output. Do not retry with `--yes`, do not delete files by hand, and do not edit the repository to make a check pass.
