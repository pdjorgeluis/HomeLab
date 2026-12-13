# Targets

**Abstract.** The installer supports four assistant tools plus a generic fallback and installs three skills per target, each in its own folder. **Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.** For each target this page says what the installer writes, which vendor page backs the location, and what could not be verified. "Location checked in docs" means the vendor's documentation said so when it was read on 2026-12-13; it never means the tool was run. Vendors change conventions: re-check the links.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

| Target | Skills go to (home-relative) | Tested here | Location checked in docs |
|--------|------------------------------|-------------|--------------------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | **yes** | yes |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | untested | yes |
| `codex` | `.codex/delegation/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `opencode` | `.config/opencode/delegation/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `generic` | `delegation/<name>/SKILL.md` | untested | not applicable |

`<name>` is `delegation-coordinator`, `delegation-lead` and `delegation-fit`, or `<name>-alt` when the name is taken by a different file. The manifest `manifest-delegation.json` goes to `$XDG_DATA_HOME/delegation` (`~/.local/share/delegation` unless the variable is set); with `--prefix DIR`, every path above and the manifest are under DIR. The checker, the templates and the examples are not installed; they run from the code folder.

## What "tested" means here

- **Everything, on Linux:** the checker, the installer and the privacy scanner have unit tests, and `bash scripts/check.sh` runs them with `HOME` and the `XDG_*` variables pointed at temporary folders. They use no network and never touch your real home folder. All of this was run on Linux with Python 3.14.
- **On Hermes, live runs of the installer.** `python3 -I -B install.py --target hermes --prefix <trial folder>` was run for a dry run (0 files written), an install (three `SKILL.md` files and the manifest), a repeat install (`UNCHANGED` for each skill), an install after one installed skill was edited (it installed `delegation-coordinator-alt` and printed `NAME COLLISION`), a plain uninstall (the edited file kept with `KEEP`) and `uninstall --yes` (0 files left). The real output is in [INSTALL.md](INSTALL.md).
- **Not tested on Hermes:** a live session that loads each skill and follows it; how Hermes behaves when two skill folders carry the same `name:` line (the `-alt` case); a named profile's skills folder; a live board running a lane of cards. This project's tests do not drive a board.
- **Not tested anywhere else:** every claim below for Claude Code, Codex and OpenCode.

## Hermes (tested, as described above)

- Writes each skill to `~/.hermes/skills/<name>/SKILL.md`. The Hermes skills page says: "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." (GROUNDS T1; page read 2026-12-13.)
- A named profile has its own home folder. The installer writes to the default location only; for a profile, copy the three skill folders by hand into that profile's skills folder. This case is **untested**.
- To confirm a skill is visible to an agent: `hermes skills list` (and, with `-p <profile>`, for that profile). The installed folder names should appear.

## Claude Code (untested)

- Writes `~/.claude/skills/<name>/SKILL.md`.
- Checked in docs (2026-12-13): "Personal skills are available across all your projects." The page's table gives the personal location as `~/.claude/skills/<skill-name>/SKILL.md` (GROUNDS T2).
- Not verified: that your Claude Code version accepts these skill files unchanged. It was not run there.

## Codex (untested)

- Writes `~/.codex/delegation/<name>/SKILL.md`. **Codex does not load these files by itself.**
- Checked in docs (2026-12-13): "In your Codex home directory (defaults to ~/.codex, unless you set CODEX_HOME), Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." (GROUNDS T3.)
- The working step is yours: copy the lines you want from the three files into `~/.codex/AGENTS.md` or a project `AGENTS.md`. No Codex-native skill mechanism was verified.

## OpenCode (untested)

- Writes `~/.config/opencode/delegation/<name>/SKILL.md`. **OpenCode does not load these files by itself.**
- Checked in docs (2026-12-13): "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." The page lists `~/.config/opencode/AGENTS.md` as the global file (GROUNDS T4).
- Not verified: pointing OpenCode at these files through its configuration. Copy the lines into `~/.config/opencode/AGENTS.md` instead.

## Generic

- Writes `~/delegation/<name>/SKILL.md` (or under `--prefix`): the same three files, for any assistant. Copy the lines you want into whatever instruction file it reads. Untested on every assistant.

## What "untested" costs you

If a target's convention has changed, the likely failure is quiet: the files sit where the tool never looks. The checker does not depend on the target; run it by hand as shown in [INSTALL.md](INSTALL.md) step 3 to confirm it works, then fix the wiring.
