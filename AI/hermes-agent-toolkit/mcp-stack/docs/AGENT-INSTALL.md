# Agent install

Steps an agent can follow to install the two skills.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

1. Read [ADOPTION.md](ADOPTION.md) first and decide whether to adopt. Do not install anything until the decision is made.
2. Choose a target: `hermes` (default), `claude-code`, `codex`, `opencode` or `generic`. For Hermes the skills go to `~/.hermes/skills/<name>/SKILL.md`; see [TARGETS.md](TARGETS.md) for the others.
3. Preview: `python3 install.py --target hermes --dry-run --yes`. It writes nothing.
4. Install: `python3 install.py --target hermes`. Two skills are added; nothing existing is changed.
5. Confirm: `hermes skills list` should list `mcp-fit` and `mcp-provision`. (Whether it shows a named profile's skills was not tested.)
6. If a skill of that name already exists and differs, the installer installs ours as `<name>-alt` and leaves yours alone; the manifest names both, so `--uninstall --yes` removes both.
7. To undo: `python3 install.py --target hermes --uninstall` (prints `KEEP` for files you edited, leaving them) or `--uninstall --yes` (removes everything).

The installer never edits a configuration, creates a service or installs a hook. It reads only this folder and the target. No network.
