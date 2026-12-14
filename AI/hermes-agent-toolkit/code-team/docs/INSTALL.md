# Install

**Abstract.** Nothing has to be installed to read the guides, run the checker or look at the example; all of it runs from this folder. Installing is for people who want their agents to pick up the method's nine skills (two for the orchestrator, seven for the workers) on their own. Preview with `python3 -I -B install.py --target hermes --dry-run`, read what it would do, then run it again without `--dry-run`. The installer adds skill files and one manifest and nothing else. It leaves configuration, profiles, services and hooks alone, never overwrites a file that exists, picks another name when one is taken, and can remove what it added. Templates, charters and the example are not installed; you copy those by hand.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

An agent doing this on a person's behalf should follow [AGENT-INSTALL.md](AGENT-INSTALL.md) instead.

Install only once you have decided the method suits you. [ADOPTION.md](ADOPTION.md) holds a decision table that your own agents can work through without changing anything.

## Before you start

- **Python 3.10 or newer.** `python3 --version` tells you. The code was written and exercised on 3.14; earlier releases were not tried.
- **Linux or another Unix-like system.** Only Linux was used.
- **`git`**, for your repository and its worktrees.
- **Nothing more.** There is nothing to download once you hold this folder.

## 1. Get the folder, and check it

Keep this folder somewhere permanent and change into it. The installer copies skills only; the checker (`tools/code-team/codecheck.py`), the templates, the charters and the example are used from here.

You may run the whole check script once. It takes a couple of minutes:

```bash
bash scripts/check.sh
```

Each step prints a heading and the last line is `ALL CHECKS PASSED`. It works in temporary folders and does not touch your real home folder.

## 2. Try the checker before installing anything

```bash
python3 -I -B tools/code-team/codecheck.py tools/code-team/example/*-RECON.md tools/code-team/example/*-BUILD.md tools/code-team/example/*-VERDICT.md tools/code-team/example/*-GATE.md
python3 -I -B tools/code-team/codecheck.py --as verdict tools/code-team/templates/verdict.md
```

The first command prints an `OK` line for each record and ends `RESULT: VALID`. The second prints `FAIL` lines and `RESULT: INVALID`; the template is unfilled on purpose. Real output, and how to read a failure, are in [OPERATIONS.md](OPERATIONS.md).

## 3. Preview, then install the skills

To see the plan without writing anything:

```bash
python3 -I -B install.py --target hermes --dry-run
```

To install:

```bash
python3 -I -B install.py --target hermes
```

| Option | What it does |
|--------|--------------|
| `--target NAME` | Chooses the tool: `hermes`, `claude-code`, `codex`, `opencode` or `generic`. |
| `--prefix DIR` | Writes under DIR rather than your real home folder; use it for a trial. |
| `--dry-run` | Prints the plan and writes nothing. |
| `--uninstall` | Removes what an earlier install recorded. |
| `--yes` | Also overwrites, or removes, files you changed after installing. |

Every folder under `tools/code-team/skills/` that holds a `SKILL.md` is installed. A finished project has nine: `code-lead-lanes`, `code-lead-spec`, `code-recon`, `code-build`, `code-rootcause`, `code-refactor`, `code-worktree`, `code-verdict` and `code-probe`. To take fewer, copy the folders you want by hand instead.

For `hermes` each skill lands in `~/.hermes/skills/<name>/SKILL.md`, and the manifest `manifest-code-team.json` in `$XDG_DATA_HOME/code-team` (`~/.local/share/code-team` when the variable is unset). The Hermes skills page puts it this way: "All skills live in ~/.hermes/skills/" (GROUNDS SL1.) That folder is the default profile's. With `--prefix DIR`, skills go to `DIR/.hermes/skills/<name>/SKILL.md` and the manifest to `DIR/manifest-code-team.json`. [TARGETS.md](TARGETS.md) covers the other tools.

### A real trial on a scratch prefix

Run on 2026-12-13 with `--prefix` set to a new temporary folder (shown as `<prefix>`) and with `HOME` and the `XDG_*` variables also set to temporary folders. Only the two orchestrator skills existed at that moment; with nine, the same two lines repeat per skill and the counts in the manifest lines change.

```text
$ python3 -I -B install.py --target hermes --prefix <prefix> --dry-run --yes
code-team install: target=hermes root=<prefix> (dry run)
SKILL     code-lead-lanes -> <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
WRITE     <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
SKILL     code-lead-spec -> <prefix>/.hermes/skills/code-lead-spec/SKILL.md
WRITE     <prefix>/.hermes/skills/code-lead-spec/SKILL.md
manifest: 2 file(s) planned under <prefix>
  skill code-lead-lanes -> code-lead-lanes
  skill code-lead-spec -> code-lead-spec
exit=0          (files after the dry run: 0)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes
code-team install: target=hermes root=<prefix>
SKILL     code-lead-lanes -> <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
WRITE     <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
SKILL     code-lead-spec -> <prefix>/.hermes/skills/code-lead-spec/SKILL.md
WRITE     <prefix>/.hermes/skills/code-lead-spec/SKILL.md
manifest: 2 file(s) recorded under <prefix>
  skill code-lead-lanes -> code-lead-lanes
  skill code-lead-spec -> code-lead-spec
exit=0          (files: the two SKILL.md files and manifest-code-team.json)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes     (a second time)
SKILL     code-lead-lanes -> <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
UNCHANGED <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
... (UNCHANGED for each skill)

$ echo 'local edit' >> <prefix>/.hermes/skills/code-lead-spec/SKILL.md
$ python3 -I -B install.py --target hermes --prefix <prefix>
COLLIDE   <prefix>/.hermes/skills/code-lead-spec/SKILL.md (exists and differs); left alone
NAME COLLISION: 'code-lead-spec' exists; the incoming skill goes to 'code-lead-spec-alt'
SKILL     code-lead-spec-alt -> <prefix>/.hermes/skills/code-lead-spec-alt/SKILL.md
WRITE     <prefix>/.hermes/skills/code-lead-spec-alt/SKILL.md
manifest: 3 file(s) recorded under <prefix>

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall
REMOVE    <prefix>/.hermes/skills/code-lead-lanes/SKILL.md
KEEP      <prefix>/.hermes/skills/code-lead-spec/SKILL.md (modified since install; use --yes to remove)
REMOVE    <prefix>/.hermes/skills/code-lead-spec-alt/SKILL.md
exit=0

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall --yes
REMOVE    <prefix>/.hermes/skills/code-lead-spec/SKILL.md
exit=0          (files left under the prefix: 0)
```

### What the installer leaves alone

- Any Hermes configuration, MCP entry, hook entry, profile, instruction file or existing skill.
- Boards, cards, worktrees, credentials and services: it creates none.
- The templates and the charters. You copy them where you need them.
- A file of the same name that differs, or one you edited since: the incoming skill goes to `<name>-alt` instead. The `-alt` copy still carries `name: <original name>` inside; what Hermes does with two skills of one name was not tried.

### A named profile

Only the default skills location is written. A named profile keeps its own home and skills folder (GROUNDS PR1), so to give a skill to one profile, copy its folder into that profile's skills folder yourself. That route is **untested**. [ADOPTION.md](ADOPTION.md) section 9 explains why you might keep the skills away from profiles you already rely on.

## 4. Copy the templates

The installer does not place these; copy each where it is used:

| Template | Destination |
|----------|-------------|
| `tools/code-team/templates/recon.md`, `build.md`, `verdict.md`, `gate.md` | A record named `YYYY-MM-DD-<slug>-RECON.md`, `-BUILD.md`, `-VERDICT.md` or `-GATE.md` in your records folder. The blank templates fail the checker on purpose |
| `tools/code-team/templates/card-body.md` | What the orchestrator fills in for every card |
| `tools/code-team/templates/lanes.md` | Your own lanes file, edited, which the orchestrator reads |
| `tools/code-team/templates/roles/*.md` | The instructions of the profile that takes the role, filled in for your repository |

## 5. Check that Hermes sees the skills

```bash
hermes skills list
```

The folder names you installed should be listed. The command only reads. Whether it shows a named profile's skills was not tried; its `--help` says `--enabled-only` used with `-p <profile>` shows which skills will load for that profile (GROUNDS CM17).

## 6. Undo

```bash
python3 -I -B install.py --target hermes --uninstall
```

Only files named in the manifest are removed. One you edited since is printed as `KEEP` and left, unless you add `--yes`. Your repositories, profiles and credentials are not touched by the installer or by its uninstall.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
