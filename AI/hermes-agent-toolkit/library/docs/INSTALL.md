# Install

**Abstract.** You do not have to install anything to read the documents, scaffold a library, run the tools or try the example: run them from this folder. Installing is only for people who want their agents to have the three skills (`library-curate`, `library-ask`, `library-fit`) so they can load them by themselves. Run `python3 install.py --target hermes --dry-run`, read the plan, then run it without `--dry-run`. The installer only adds skills: it never edits a configuration, never creates a service, never installs the hook, never changes anything that exists, installs under another name when a skill of the same name differs, and can undo itself.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested. (If an AI agent is installing for you, send it to [AGENT-INSTALL.md](AGENT-INSTALL.md).)

Install only after you have decided that keeping a library suits you. [ADOPTION.md](ADOPTION.md) helps you decide, and the `library-fit` skill does the same read-only.

## Before you start

- **Python 3.10 or newer.** Check with `python3 --version`. (The project was developed and run on 3.14; older versions are untested.)
- **A Unix-like system.** Everything was run on Linux only.
- **Nothing else** for the library, its tools and the skills: no packages, no network once you have the folder. The optional server needs the `mcp` package, `curl` for the hook and `systemd` for the example unit; see [SERVER.md](SERVER.md). The installer does not install any of them.

## 1. Get the folder, and check it

Put the folder where you can keep it, then `cd` into it. **Keep the folder:** the installer copies only the three skills, so the tools (`tools/library/ingest.py`, `lint.py`, `init.py`, `libserver/`), the templates and the example stay here and run from here.

Optional but recommended, run every check once:

```bash
bash scripts/check.sh
```

It prints a heading per step and ends with `ALL CHECKS PASSED`. The checks use temporary folders and never touch your real home folder. Without the `mcp` package the server tests are skipped with a message that says so; with it they run.

## 2. Try the tools without installing anything

```bash
python3 -I -B tools/library/lint.py --root tools/library/example/library
python3 -I -B tools/library/init.py /tmp/my-first-library
python3 -I -B tools/library/lint.py --root /tmp/my-first-library
```

The first prints `RESULT: OK`; so does the third on the fresh scaffold. See [OPERATIONS.md](OPERATIONS.md) for ingest and the command-line search.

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
| `--yes` | Overwrite or remove files you edited after install, too. The old file is first moved to `<file>.bak-<timestamp>` when overwriting. |

Where things go for `hermes`: `~/.hermes/skills/<name>/SKILL.md` for each of the three skills, and a manifest `manifest-library.json` under `$XDG_DATA_HOME/library` (`~/.local/share/library` unless the variable is set). With `--prefix DIR`, the skills go to `DIR/.hermes/skills/<name>/SKILL.md` and the manifest to `DIR/manifest-library.json`. The other targets are listed in [TARGETS.md](TARGETS.md).

### A real trial, on a scratch prefix

Run on 2026-12-13 with `--prefix` pointing at a new temporary folder (shown as `<prefix>`), with `HOME` and the `XDG_*` variables also pointed at temporary folders. Lines are shortened to the part that matters.

```text
$ python3 -I -B install.py --target hermes --prefix <prefix> --dry-run --yes
library install: target=hermes root=<prefix> (dry run)
SKILL     library-curate -> <prefix>/.hermes/skills/library-curate/SKILL.md
WRITE     <prefix>/.hermes/skills/library-curate/SKILL.md
... (the same two lines for library-ask and library-fit)
manifest: 3 file(s) planned under <prefix>
  skill library-curate -> library-curate
  skill library-ask -> library-ask
  skill library-fit -> library-fit
exit=0          (files after the dry run: 0)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes
... three WRITE lines; "manifest: 3 file(s) recorded under <prefix>"
exit=0          (files: three SKILL.md and manifest-library.json)

$ python3 -I -B install.py --target hermes --prefix <prefix> --yes     (a second time)
UNCHANGED <prefix>/.hermes/skills/library-curate/SKILL.md
UNCHANGED <prefix>/.hermes/skills/library-ask/SKILL.md
UNCHANGED <prefix>/.hermes/skills/library-fit/SKILL.md

$ echo "local edit" >> <prefix>/.hermes/skills/library-curate/SKILL.md
$ python3 -I -B install.py --target hermes --prefix <prefix>
COLLIDE   <prefix>/.hermes/skills/library-curate/SKILL.md (exists and differs); left alone
NAME COLLISION: 'library-curate' exists; the incoming skill goes to 'library-curate-alt'
WRITE     <prefix>/.hermes/skills/library-curate-alt/SKILL.md
...

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall
KEEP      <prefix>/.hermes/skills/library-curate/SKILL.md (modified since install; use --yes to remove)
REMOVE    <prefix>/.hermes/skills/library-ask/SKILL.md
REMOVE    <prefix>/.hermes/skills/library-fit/SKILL.md
REMOVE    <prefix>/.hermes/skills/library-curate-alt/SKILL.md

$ python3 -I -B install.py --target hermes --prefix <prefix> --uninstall --yes
REMOVE    <prefix>/.hermes/skills/library-curate/SKILL.md
                (files left under the prefix: 0)
```

Around the whole run, the checksum of the real `~/.hermes/config.yaml` was identical before and after, and the number of systemd user unit files with "library" in their name was the same before and after (the installer touches neither).

### What the installer will not do

- It never edits a Hermes configuration, an MCP entry, a hook entry, a profile, a soul, an instruction file or an existing skill.
- It never creates a service and never starts the server.
- It never installs the hook. Those are your decisions; [SERVER.md](SERVER.md) shows the snippets.
- If a skill of the same name exists and differs, or you edited the installed copy, it leaves that file alone and installs ours as `<name>-alt`. The `-alt` copy still says `name: <original name>` inside; how Hermes behaves with two skills of one name was not tested.

## 4. Check that Hermes sees them

```bash
hermes skills list
```

The three names should appear. (This only reads.)

## 5. Undo

```bash
python3 -I -B install.py --target hermes --uninstall
```

Only files recorded in the manifest are removed. A file you edited since is kept and printed as `KEEP` unless you add `--yes`. A `.bak-` copy made by an earlier `--yes` overwrite is not removed. Your libraries are never touched by the installer or its uninstall.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
