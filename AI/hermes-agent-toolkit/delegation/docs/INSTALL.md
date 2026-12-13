# Install

**Abstract.** You do not have to install anything to read the documents, copy the templates or run the checker: run them from this folder. Installing is for people who want their agents to have the three skills (`delegation-coordinator`, `delegation-lead`, `delegation-fit`) so they can load them by themselves. Run `python3 install.py --target hermes --dry-run`, read the plan, then run it without `--dry-run`. The installer only adds skills, never changes anything that exists, installs under another name when a skill of the same name is already there, and can undo itself.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. (If an AI agent is installing for you, send it to [AGENT-INSTALL.md](AGENT-INSTALL.md).)

Install only after you have decided that this way of working suits you. [ADOPTION.md](ADOPTION.md) helps you decide, and the `delegation-fit` skill does the same read-only.

## Before you start

- **Python 3.10 or newer.** Check with `python3 --version`. (The project was developed and run on 3.14; older versions are untested.)
- **A Unix-like system.** The tests and the installer were run on Linux only; Windows is untested.
- **Nothing else.** There are no packages to install and no network access is needed once you have the folder.

## 1. Get the code, and check it

Put the folder where you can keep it, then `cd` into it. **Keep the folder:** the installer copies only the three skills, so the checker (`tools/delegation/cardcheck.py`), the templates and the examples stay here and run from here.

Optional but recommended, run every check once:

```bash
bash scripts/check.sh
```

It prints a heading per step and ends with `ALL CHECKS PASSED`. The checks use temporary folders and never touch your real home folder.

## 2. Preview, then install

See what would be written, with nothing written:

```bash
python3 install.py --target hermes --dry-run
```

Then install:

```bash
python3 install.py --target hermes
```

The options (the same ones `python3 install.py --help` prints):

| Option | Meaning |
|--------|---------|
| `--target NAME` | Which tool to prepare: `hermes`, `claude-code`, `codex`, `opencode` or `generic` (the default). |
| `--prefix DIR` | Put everything under DIR instead of your real home folder. Good for a trial. |
| `--dry-run` | Print the plan; write nothing. |
| `--uninstall` | Remove what a previous install recorded. |
| `--yes` | Overwrite or remove files you edited after install, too. The old file is first moved to `<file>.bak-<timestamp>` when overwriting. |

### What gets written

- Three files, one per skill: `<skills folder>/<name>/SKILL.md`. For Hermes the skills folder is `.hermes/skills` under your home folder (or under DIR with `--prefix`).
- `manifest-delegation.json`, the list of everything the installer wrote and the name each skill was installed under. Uninstall uses it. With `--prefix DIR` it is in DIR. Without `--prefix` it is in `$XDG_DATA_HOME/delegation`, which is `~/.local/share/delegation` unless you set `XDG_DATA_HOME`.

The installer never edits a profile, a soul, an instruction file, a configuration file, an existing skill or a board, and it creates no profile, board or card.

### The real output of a trial

These runs used a trial folder as the prefix (`<folder>` below is that folder, shortened). First, a dry run with `--yes`:

```text
delegation install: target=hermes root=<folder> (dry run)
SKILL     delegation-coordinator -> <folder>/.hermes/skills/delegation-coordinator/SKILL.md
WRITE     <folder>/.hermes/skills/delegation-coordinator/SKILL.md
SKILL     delegation-lead -> <folder>/.hermes/skills/delegation-lead/SKILL.md
WRITE     <folder>/.hermes/skills/delegation-lead/SKILL.md
SKILL     delegation-fit -> <folder>/.hermes/skills/delegation-fit/SKILL.md
WRITE     <folder>/.hermes/skills/delegation-fit/SKILL.md
manifest: 3 file(s) planned under <folder>
  skill delegation-coordinator -> delegation-coordinator
  skill delegation-lead -> delegation-lead
  skill delegation-fit -> delegation-fit
```

It exited 0 and `find <folder> -type f | wc -l` printed 0: nothing was written. The real install printed the same lines, with `manifest: 3 file(s) recorded under <folder>` at the end, and then `find <folder> -type f` listed four files: the three `SKILL.md` files and `manifest-delegation.json`.

Running the same install again changes nothing and says so:

```text
SKILL     delegation-coordinator -> <folder>/.hermes/skills/delegation-coordinator/SKILL.md
UNCHANGED <folder>/.hermes/skills/delegation-coordinator/SKILL.md
SKILL     delegation-lead -> <folder>/.hermes/skills/delegation-lead/SKILL.md
UNCHANGED <folder>/.hermes/skills/delegation-lead/SKILL.md
SKILL     delegation-fit -> <folder>/.hermes/skills/delegation-fit/SKILL.md
UNCHANGED <folder>/.hermes/skills/delegation-fit/SKILL.md
```

(The first line, `delegation install: target=hermes root=<folder>`, and the closing `manifest:` lines are left out here.) The exit status was 0.

### If a skill name is already taken

Suppose a skill called `delegation-coordinator` already exists and differs from ours (a different skill, or ours after you edited it). The installer does not overwrite it. It prints a `COLLIDE` line and a notice, installs the incoming skill as `delegation-coordinator-alt`, and records that name in the manifest. The other two skills are not affected unless they collide too. I tested this by appending a line to an installed `delegation-coordinator/SKILL.md` and running the installer again:

```text
COLLIDE   <folder>/.hermes/skills/delegation-coordinator/SKILL.md (exists and differs); left alone
NAME COLLISION: 'delegation-coordinator' exists; the incoming skill goes to 'delegation-coordinator-alt'
SKILL     delegation-coordinator-alt -> <folder>/.hermes/skills/delegation-coordinator-alt/SKILL.md
WRITE     <folder>/.hermes/skills/delegation-coordinator-alt/SKILL.md
SKILL     delegation-lead -> <folder>/.hermes/skills/delegation-lead/SKILL.md
UNCHANGED <folder>/.hermes/skills/delegation-lead/SKILL.md
SKILL     delegation-fit -> <folder>/.hermes/skills/delegation-fit/SKILL.md
UNCHANGED <folder>/.hermes/skills/delegation-fit/SKILL.md
manifest: 4 file(s) recorded under <folder>
  skill delegation-coordinator -> delegation-coordinator-alt
  skill delegation-lead -> delegation-lead
  skill delegation-fit -> delegation-fit
```

It exited 0, so read the lines. Two limits. First, the installer copies each `SKILL.md` unchanged, so the `-alt` copy still says `name: delegation-coordinator` inside. I did not test how Hermes behaves when two skill folders carry the same `name:` line; if your tool lists both, edit the `name:` line in the `-alt` copy. Second, `--yes` replaces the existing file after backing it up as `<file>.bak-<timestamp>`; use it only when you mean to.

### For a named profile

The installer writes to Hermes's default skills location. A named profile has its own home folder, so for a profile you copy the three skill folders by hand into that profile's skills folder. That case is untested.

## 3. Check that it works

Run the checker on a worked example, and on the unfilled template, which it must reject:

```bash
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/example/card-solo.md
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/templates/card.md
```

The first prints `PASS` and `RESULT: OK`. The second prints `FAIL` lines and `RESULT: INVALID`, because the template is unfilled on purpose. The README shows the real output. Then check that the skills are in place (Hermes, no prefix):

```bash
find ~/.hermes/skills -path '*delegation*' -name SKILL.md
```

It prints one path per installed skill: three, or four if a `-alt` copy was made. With `--prefix DIR`, look under `DIR/.hermes/skills`. Start a fresh session of the agent so it lists the new skills; I did not test whether a session that was already running notices them.

## Uninstalling

```bash
python3 install.py --target hermes --uninstall
```

(Add `--prefix DIR` if you used one.) Only files recorded in the manifest are removed. A file you edited since install is kept, with a line that starts `KEEP`, unless you add `--yes`. The real output of the trial above, after the `-alt` copy was made and the original coordinator skill had been edited:

```text
delegation uninstall: root=<folder>
KEEP      <folder>/.hermes/skills/delegation-coordinator/SKILL.md (modified since install; use --yes to remove)
REMOVE    <folder>/.hermes/skills/delegation-lead/SKILL.md
REMOVE    <folder>/.hermes/skills/delegation-fit/SKILL.md
REMOVE    <folder>/.hermes/skills/delegation-coordinator-alt/SKILL.md
```

Two files were left: the edited skill and the manifest, which stays so you can finish. Then `python3 install.py --target hermes --prefix <folder> --uninstall --yes` printed `REMOVE` for the edited file, and `find <folder> -type f | wc -l` printed 0. The `-alt` copy is in the manifest, so the plain `--uninstall --yes` removes it as well. Directories the installer created are removed when they are empty. A `.bak-` copy made by an earlier `--yes` overwrite is never removed, and a skill that was there before and caused a collision is never touched.

## Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `NAME COLLISION ... goes to '...-alt'` | A different skill, or an edited copy, already has that name. See "If a skill name is already taken" above. |
| `KEEP ... (modified since install ...)` on uninstall | You edited that skill. Keep it, or add `--yes` to remove it. |
| `install.py: missing source file ...` | You are not in the project folder, or a skill file is missing. |
| `install.py: unreadable manifest ...; refusing to touch anything` | The manifest file is damaged. Look at it; do not delete skills by hand. |
| `privacy-scan: FAILED ...` (from `check.sh`) | A file contains a forbidden pattern; remove the text, do not weaken the scanner. |
