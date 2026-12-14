# Install

**Abstract.** You do not have to install anything to read the documents, run the checker or try the example: run them from this folder. Installing is only for people who want their agents to load the method's skills by themselves (four for the method and nine for products). Run `python3 -I -B install.py --target hermes --dry-run`, read the plan, then run it without `--dry-run`. The installer only adds skills: it never edits a configuration, a profile, a service or a hook, never changes anything that exists, installs under another name when a skill of the same name differs, and can undo itself. The templates, the role charters and the example are not installed; you copy them yourself.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. (If an AI agent is installing for you, send it to [AGENT-INSTALL.md](AGENT-INSTALL.md).)

Install only after you have decided that the method suits you. [ADOPTION.md](ADOPTION.md) helps you decide, and the `it-team-fit` skill does the same read-only.

## Before you start

- **Python 3.10 or newer.** Check with `python3 --version`. (The project was developed and run on 3.14; older versions are untested.)
- **A Unix-like system.** Everything was run on Linux only.
- **`git`**, to keep your own runbooks repository.
- **Nothing else:** no packages and no network once you have the folder.

## 1. Get the folder, and check it

Put the folder where you can keep it, then `cd` into it. **Keep the folder:** the installer copies only the skills. The checker (`tools/it-team/plancheck.py`), the templates, the role charters and the example stay here and run from here.

Optional but recommended, run every check once:

```bash
bash scripts/check.sh
```

It prints a heading per step and ends with `ALL CHECKS PASSED`. The checks use temporary folders and never touch your real home folder.

## 2. Try the checker without installing anything

```bash
python3 -I -B tools/it-team/plancheck.py tools/it-team/example/*-PLAN.md tools/it-team/example/*-APPLY.md
python3 -I -B tools/it-team/plancheck.py --as plan tools/it-team/templates/plan.md
```

The first prints `RESULT: VALID`. The second prints `FAIL` lines and `RESULT: INVALID`, because the template is deliberately unfilled. [OPERATIONS.md](OPERATIONS.md) shows the real output and how to read a failure.

## 3. Preview, then install the skills

See what would be written, with nothing written:

```bash
python3 -I -B install.py --target hermes --dry-run
```

Then install:

```bash
python3 -I -B install.py --target hermes
```

| Option | Meaning |
|--------|---------|
| `--target NAME` | Which tool to prepare: `hermes`, `claude-code`, `codex`, `opencode` or `generic`. |
| `--prefix DIR` | Put everything under DIR instead of your real home folder. Good for a trial. |
| `--dry-run` | Print the plan; write nothing. |
| `--uninstall` | Remove what a previous install recorded. |
| `--yes` | Overwrite or remove files you edited after install, too. |

The installer places **every skill folder it finds** under `tools/it-team/skills/`: four method skills (`it-tiers-and-gates`, `it-lead-routing`, `it-operator-card`, `it-team-fit`) and nine product skills. To install fewer, copy the folders you want by hand instead of running the installer.

Where things go for `hermes`: `~/.hermes/skills/<name>/SKILL.md` for each skill, and a manifest `manifest-it-team.json` under `$XDG_DATA_HOME/it-team` (`~/.local/share/it-team` unless the variable is set). Hermes says "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." (GROUNDS K1.) That folder belongs to your default profile. With `--prefix DIR`, the skills go to `DIR/.hermes/skills/<name>/SKILL.md` and the manifest to `DIR/manifest-it-team.json`. The other targets are listed in [TARGETS.md](TARGETS.md).

### A real trial, on a scratch prefix

Run on 2026-12-13 with `--prefix` pointing at a new temporary folder (shown as `<prefix>`), with `HOME` and the `XDG_*` variables also pointed at temporary folders. It was run when the four method skills existed; with all thirteen, the same two lines repeat for each skill and the manifest counts change. Lines are shortened to the part that matters.

```text
$ python3 -I -B install.py --target hermes --prefix <prefix> --dry-run --yes
it-team install: target=hermes root=<prefix> (dry run)
SKILL     it-lead-routing -> <prefix>/.hermes/skills/it-lead-routing/SKILL.md
WRITE     <prefix>/.hermes/skills/it-lead-routing/SKILL.md
... (the same two lines for each other skill)
manifest: 4 file(s) planned under <prefix>
  skill it-lead-routing -> it-lead-routing
  ...
exit=0          (files after the dry run: 0)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes
... one WRITE line per skill; "manifest: 4 file(s) recorded under <prefix>"
exit=0          (files: the four SKILL.md files and manifest-it-team.json)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes     (a second time)
UNCHANGED <prefix>/.hermes/skills/it-lead-routing/SKILL.md
... (UNCHANGED for each skill)

$ echo 'local edit' >> <prefix>/.hermes/skills/it-team-fit/SKILL.md
$ python3 -I -B install.py --target hermes --prefix <prefix>
COLLIDE   <prefix>/.hermes/skills/it-team-fit/SKILL.md (exists and differs); left alone
NAME COLLISION: 'it-team-fit' exists; the incoming skill goes to 'it-team-fit-alt'
SKILL     it-team-fit-alt -> <prefix>/.hermes/skills/it-team-fit-alt/SKILL.md
WRITE     <prefix>/.hermes/skills/it-team-fit-alt/SKILL.md
...

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall
REMOVE    <prefix>/.hermes/skills/it-lead-routing/SKILL.md
REMOVE    <prefix>/.hermes/skills/it-operator-card/SKILL.md
KEEP      <prefix>/.hermes/skills/it-team-fit/SKILL.md (modified since install; use --yes to remove)
REMOVE    <prefix>/.hermes/skills/it-tiers-and-gates/SKILL.md
REMOVE    <prefix>/.hermes/skills/it-team-fit-alt/SKILL.md

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall --yes
REMOVE    <prefix>/.hermes/skills/it-team-fit/SKILL.md
                (files left under the prefix: 0)
```

### What the installer will not do

- It never edits a Hermes configuration, an MCP entry, a hook entry, a profile, a soul, an instruction file or an existing skill.
- It never creates a profile, a board, a card, a credential or a service.
- It never installs the templates or the role charters. Those are yours to copy.
- If a skill of the same name exists and differs, or you edited the installed copy, it leaves that file alone and installs this one as `<name>-alt`. The `-alt` copy still says `name: <original name>` inside; how Hermes behaves with two skills of one name was not tested.

### A named profile

The installer writes to the default skills location only. A named profile has its own home and its own skills folder (GROUNDS P1). To give a skill to one named profile, copy its folder by hand into that profile's skills folder. That case is **untested**. [ADOPTION.md](ADOPTION.md) section 9 explains why you may want to keep the skills out of the profiles you already use.

## 4. Copy the templates

The installer does not copy these. Copy them where they are used:

| Template | Goes to |
|----------|---------|
| `tools/it-team/templates/runbooks-readme.md` | `README.md` of your runbooks repository |
| `tools/it-team/templates/tier-table.md` | `shared/tier-table.md` of your runbooks repository |
| `tools/it-team/templates/plan.md` and `apply.md` | A plan and its apply record, named `YYYY-MM-DD-<slug>-PLAN.md` and `-APPLY.md`, under `runbooks/<domain>/` |
| `tools/it-team/templates/card-body.md` and `decision-request.md` | Used by the lead when it writes a card or asks the human |
| `tools/it-team/templates/roles/*.md` | Into the instructions of the profile that takes the role, filled in for your lab |

## 5. Check that Hermes sees the skills

```bash
hermes skills list
```

The installed folder names should appear. (This only reads. Whether it shows a named profile's skills was not tested; `hermes skills list --enabled-only` with `-p <profile>` is documented in its `--help` text to show which skills will load for that profile, GROUNDS C19.)

## 6. Undo

```bash
python3 -I -B install.py --target hermes --uninstall
```

Only files recorded in the manifest are removed. A file you edited since is kept and printed as `KEEP` unless you add `--yes`. Your runbooks repository, your profiles and your credentials are never touched by the installer or its uninstall.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
