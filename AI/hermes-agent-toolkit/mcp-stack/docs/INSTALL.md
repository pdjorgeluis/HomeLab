# Install

Installing the two skills.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

You do not have to install anything to read the documents, run the audit tool or measure a server. The two skills are `mcp-fit` (a read-only assessment of fit) and `mcp-provision` (the procedure for choosing, scoping, authenticating and verifying a profile's servers).

```bash
python3 install.py --target hermes --dry-run   # preview, writes nothing
python3 install.py --target hermes             # install the two skills
```

Each skill goes into its own folder under the target's skills location: for Hermes, `~/.hermes/skills/<name>/SKILL.md`. If a skill of that name already exists and differs, the installer leaves it alone, prints a notice and installs ours as `<name>-alt`. It only adds skills: it never edits a configuration, creates a service or installs a hook, and `--uninstall` removes what it installed.

## Options

| Option | What it does |
|--------|--------------|
| `--target hermes\|claude-code\|codex\|opencode\|generic` | Which assistant's skills folder (default `hermes`) |
| `--prefix DIR` | Install under DIR instead of the real home directory (for trials) |
| `--dry-run` | Print the plan; write nothing |
| `--uninstall` | Remove what this installer installed |
| `--yes` | Overwrite or remove edited files too |

## Round trip on a scratch prefix (what was run)

```bash
T=$(mktemp -d)
python3 -I -B install.py --target hermes --prefix $T --dry-run --yes   # 0 files written
python3 -I -B install.py --target hermes --prefix $T --yes             # installs 2 SKILL.md + a manifest
python3 -I -B install.py --target hermes --prefix $T                   # UNCHANGED for each skill
# after appending a line to an installed skill:
python3 -I -B install.py --target hermes --prefix $T                   # installs <name>-alt and leaves the edited file
python3 -I -B install.py --target hermes --prefix $T --uninstall       # KEEP for the edited file
python3 -I -B install.py --target hermes --prefix $T --uninstall --yes # 0 files left
```

The installer prints `UNCHANGED` twice on a repeat install, `NAME COLLISION: '...' exists; the incoming skill goes to '...-alt'` on a collision, `KEEP` on a plain uninstall of an edited file, and removes everything on `--uninstall --yes`.

It never touches `~/.hermes/config.yaml`, any profile's `config.yaml`, services or hooks. Before and after, `sha256sum ~/.hermes/config.yaml` and the sizes of every `~/.hermes/profiles/*/config.yaml` are unchanged.

See [docs/AGENT-INSTALL.md](AGENT-INSTALL.md). Privacy: [docs/PRIVACY.md](PRIVACY.md). Where each skill goes: [docs/TARGETS.md](TARGETS.md).

## Undo

`python3 install.py --target hermes --uninstall` removes what it installed and prints `KEEP` for any skill you edited after install (leaving it in place). `python3 install.py --target hermes --uninstall --yes` removes everything, including edited files.
