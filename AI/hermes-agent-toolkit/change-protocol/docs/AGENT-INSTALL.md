# Installing change-protocol (for agents)

**Abstract.** You are an AI agent installing change-protocol for a person.
Follow the numbered steps in order. Every step ends with a **Verify** command
and the result you must see before moving on. If a result differs, stop and
report it; do not improvise. Never write, print or ask to be told a secret.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. Say so to the person when you report.

## Ground rules

- Ask the person; do not guess. You need two answers (step 2).
- Install only what they chose. Do not add targets they did not ask for.
- Do not use `--yes` unless the person has agreed to overwrite a differing
  file. `--yes` backs the old file up as `<file>.bak-<timestamp>` first.
- Do not edit the person's existing instruction files (`AGENTS.md`,
  `CLAUDE.md` or others). The installer never does either; show the person the
  snippet and let them decide.
- Do not create a git repository, a `CHANGELOG.md` or a `runbooks/` folder for
  the person's setup as part of installing. That is a separate decision for
  them (see step 9).
- Windows is not supported. Stop if you are on Windows.
- Run the installed checker with `python3 -I -B`, as the steps below do. Without
  `-B`, Python leaves `__pycache__` files in the install folder. (Uninstall
  removes bytecode caches under the folders it created, but do not rely on
  that.)

## Steps

### 1. Check the environment

```
python3 --version
```

**Verify:** prints `Python 3.10` or a higher version (`Python 3.14.9`, for
example). If the version is lower or the command is missing, stop: Python 3.10
or newer is required.

### 2. Ask the person two questions

1. Which target: `hermes`, `claude-code`, `codex`, `opencode` or `generic`?
2. Install under the default folder (`~/.local/share/change-protocol`) or a
   `--prefix DIR` of their choice?

Remember: only `hermes` has been tested. Tell them if they pick another target.

**Verify:** you hold two explicit answers. Set shell variables for the rest
(replace the values):

```
TARGET=hermes; ROOT="$HOME/.local/share/change-protocol"
```

If they chose a prefix, set `ROOT` to it and add `--prefix "$ROOT"` to the
installer commands below (the examples show it as `PFX`):

```
PFX=""            # or: PFX="--prefix $ROOT"
```

(If you set `PFX` to a prefix, write the command with `$PFX` unquoted, as the
examples do, so the shell splits it into two words.)

### 3. Be in the code folder

```
cd /path/to/change-protocol && test -f install.py && test -d tools/changeprotocol && echo REPO-OK
```

**Verify:** prints `REPO-OK`. If the folder is not on disk, get it from the
location the person gives you, then repeat this step.

### 4. Run the project's own checks (recommended)

```
bash scripts/check.sh; echo "exit=$?"
```

**Verify:** the output ends with `ALL CHECKS PASSED` and `exit=0`. These checks
use temporary folders and never touch the person's real home directory. If
they fail, stop and report the first `FAILED:` line.

### 5. Dry run

```
python3 install.py --target "$TARGET" $PFX --dry-run; echo "exit=$?"
```

**Verify:** `exit=0`; every line starts with `WRITE`, `UNCHANGED` or
`OVERWRITE` (never `SKIP`) except the first and the last; the first line begins
`change-protocol install:` and the last begins `manifest:`. If you see `SKIP`
lines or `exit=1`, a differing file is already there: show the person the
paths, and continue only if they approve `--yes`.

### 6. Install

```
python3 install.py --target "$TARGET" $PFX; echo "exit=$?"
```

Add `--yes` only if the person approved overwriting in step 5.

**Verify:** `exit=0`, and the manifest file exists:

```
test -f "$ROOT/.cp-manifest.json" && echo MANIFEST-OK
```

prints `MANIFEST-OK`. Keep the printed list of files: you will report it.

### 7. Check the installed checker runs

```
python3 -I -B "$ROOT/tools/changeprotocol/chgcheck.py" --kind changelog "$ROOT/tools/changeprotocol/example/CHANGELOG.md"; echo "exit=$?"
```

**Verify:** the first line begins `PASS`, the next is `RESULT: OK`, and
`exit=0`. Then confirm the checker still refuses an unfilled template:

```
python3 -I -B "$ROOT/tools/changeprotocol/chgcheck.py" --kind entry "$ROOT/tools/changeprotocol/templates/changelog-entry.md" >/dev/null; echo "exit=$?"
```

**Verify:** `exit=1`. (This shows the installed files run. It says nothing
about whether any record is true: the checker checks shape only.)

### 8. Check the target file

Find the file the installer wrote for the target in the output of step 6, then
confirm it exists and names the install folder:

```
grep -c "$ROOT" PATH_TO_THE_TARGET_FILE
```

**Verify:** the count is 1 or more. (For `hermes` and `claude-code` the file is
`SKILL.md` in a folder named `change-protocol`; for `codex`, `opencode` and
`generic` it is a snippet file for the person to include in their own
instructions. Do not include it yourself.)

For `hermes` with no `--prefix`, you may also run `hermes skills list` and look
for a `change-protocol` row. Skip this if the person's Hermes data root is
not the one they expect you to inspect.

### 9. Report

Tell the person, in plain terms: what you installed and where; the manifest
file list; which of steps 4 to 8 passed and which you skipped; and that only
Hermes has been tested, so their target, if different, is untested. Mention how
to undo it (below). Do not report a skipped check as passed.

Then offer, without doing it unasked, to set up the method for their own
setup: a git repository, a `CHANGELOG.md` and a `runbooks/` folder. See
[WORKFLOW.md](WORKFLOW.md).

## Undoing the install

```
python3 install.py --uninstall $PFX; echo "exit=$?"
```

**Verify:** `exit=0` and the manifest file is gone
(`test ! -f "$ROOT/.cp-manifest.json" && echo GONE` prints `GONE`). Only files
recorded in the manifest are removed; edited files are kept unless `--yes` is
given. A `.bak-` copy made by an earlier `--yes` overwrite is never removed.

## If something fails

Stop and report the exact command, its exit status and its output. Do not retry
with `--yes`, do not delete files by hand, and do not edit the repository to
make a check pass.
