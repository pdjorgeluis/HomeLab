# Targets

**Abstract.** Four assistant tools, and a generic fallback, are supported by the installer; each skill goes in a folder of its own. Only Hermes was tried. For each target the sections below give what the installer writes, the vendor page that backs the location and what could not be checked. "Location checked in docs" means that the vendor's documentation said so on 2026-12-13; it never means the tool was run. Vendors change conventions, so re-check the links.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

| Target | Folder under home | Tried here | Vendor page checked |
|--------|-------------------|------------|---------------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | **yes** | yes |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | no | yes |
| `codex` | `.codex/code-team/<name>/SKILL.md` | no | partly: only where `AGENTS.md` lives |
| `opencode` | `.config/opencode/code-team/<name>/SKILL.md` | no | partly: only where `AGENTS.md` lives |
| `generic` | `code-team/<name>/SKILL.md` | no | not applicable |

`<name>` is a skill's folder name (`code-lead-lanes`, `code-lead-spec` and the seven craft skills), or `<name>-alt` when a different file already has the name. The manifest `manifest-code-team.json` is written under `$XDG_DATA_HOME/code-team` (`~/.local/share/code-team` if the variable is unset); with `--prefix DIR` the folders above and the manifest all sit inside DIR. The checker, the templates, the charters and the example are not installed and run from the code folder.

## What "tested" means here

- **On Linux, everything with unit tests.** The checker, installer and privacy scanner have them, and `bash scripts/check.sh` runs them with `HOME` and the `XDG_*` variables aimed at temporary folders, with no network and without touching your real home folder. Python 3.14 on Linux was the only combination used.
- **On Hermes, the installer itself.** A run of `python3 -I -B install.py --target hermes --prefix <trial folder>` covered a dry run (0 files written), an install (the `SKILL.md` files and the manifest), a second install (`UNCHANGED` per skill), an install after one installed skill was edited (a `-alt` copy appeared and `NAME COLLISION` was printed), a plain uninstall (the edited file stayed, marked `KEEP`) and `uninstall --yes` (0 files left). The output is in [INSTALL.md](INSTALL.md).
- **On Hermes, `--help` text.** Every command this project names had its `--help` read, so the flags used are ones the installed version shows. Commands that create, change or delete were not run ([GROUNDS.md](GROUNDS.md), section "Commands").
- **Not tried on Hermes:** a live chat that loads each skill and follows it; a card whose workspace kind is `worktree`; a fix round or an ESCALATE on a live board (a bug lane with an orchestrator and three workers shipped at round 0 in two small runs, with `dir:` workspaces; see [ADOPTION.md](ADOPTION.md)); two skill folders with the same `name:` line (the `-alt` case); a named profile's skills folder; whether a variable from a profile's environment file reaches a worker's terminal commands; whether stock Hermes denies a chosen git command for a card's worker.
- **Not tried anywhere else:** every statement below about Claude Code, Codex and OpenCode, and every platform other than Linux.

## Hermes (tried, as described above)

- Each skill goes to `~/.hermes/skills/<name>/SKILL.md`; the Hermes skills page has it as "All skills live in ~/.hermes/skills/" (GROUNDS SL1; page read 2026-12-13.)
- A named profile has its own home folder (GROUNDS PR1). The installer writes the default location only; for a profile, copy the skill folders into that profile's skills folder by hand. This case is **untested**.
- To see that a skill is visible to an agent, run `hermes skills list`; the installed folder names should be there. Whether it lists a named profile's skills was not tried.
- The roles, board and approval commands the method uses are Hermes's own; [OPERATIONS.md](OPERATIONS.md) lists them with their `--help` lines.

## Claude Code (untested)

- Skill files go to `~/.claude/skills/<name>/SKILL.md`.
- On the vendor page: "Personal skills are available across all your projects." Its table lists the personal location as `~/.claude/skills/<skill-name>/SKILL.md` (GROUNDS OT1, OT1b; read 2026-12-13).
- Not verified: that your Claude Code version accepts these skill files as they are. It was not run there. The board, profiles and approvals in this project are Hermes's; nothing here maps them to Claude Code.

## Codex (untested)

- Skill files go to `~/.codex/code-team/<name>/SKILL.md`, and **Codex does not load them by itself.**
- On the vendor page, for its home directory: "Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." (GROUNDS OT2; read 2026-12-13).
- The step that works is yours: copy the lines you want from the skill files into `~/.codex/AGENTS.md` or a project `AGENTS.md`. No Codex-native skill mechanism was checked.

## OpenCode (untested)

- Skill files go to `~/.config/opencode/code-team/<name>/SKILL.md`, and **OpenCode does not load them by itself.**
- On the vendor page: "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." It names `~/.config/opencode/AGENTS.md` as the global file (GROUNDS OT3; read 2026-12-13).
- Not verified: pointing OpenCode at these files through its configuration. Put the lines into `~/.config/opencode/AGENTS.md` instead.

## Generic

- Writes `~/code-team/<name>/SKILL.md` (or under `--prefix`): the same files, for any assistant. Paste what you want into whichever instruction file your assistant reads. Untried on every assistant.

## What "untested" costs you

When a target's convention has moved, the likely failure is silent: the skills are installed in a folder the tool never reads. The checker does not depend on the target. Run it by hand as in [INSTALL.md](INSTALL.md) step 2 to confirm it works, then repair the wiring.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
