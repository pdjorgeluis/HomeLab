# Targets

**Abstract.** The installer supports four assistant tools plus a generic fallback and installs three skills per target, each in its own folder. **Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.** For each target this page says what the installer writes, which vendor page backs the location, and what could not be verified. "Location checked in docs" means the vendor's documentation said so when it was read on 2026-12-13; it never means the tool was run. Vendors change conventions: re-check the links.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

| Target | Skills go to (home-relative) | Tested here | Location checked in docs |
|--------|------------------------------|-------------|--------------------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | **yes** | yes |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | untested | yes |
| `codex` | `.codex/library/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `opencode` | `.config/opencode/library/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `generic` | `library/<name>/SKILL.md` | untested | not applicable |

`<name>` is `library-curate`, `library-ask` and `library-fit`, or `<name>-alt` when the name is taken by a different file. The manifest `manifest-library.json` goes to `$XDG_DATA_HOME/library` (`~/.local/share/library` unless the variable is set); with `--prefix DIR`, every path above and the manifest are under DIR. The tools, the templates and the example library are not installed; they run from the code folder. The optional server and hook are not installed for any target.

## What "tested" means here

- **Everything, on Linux:** the tools, the installer and the privacy scanner have unit tests, and `bash scripts/check.sh` runs them with `HOME` and the `XDG_*` variables pointed at temporary folders. They use no network and never touch your real home folder. All of this was run on Linux with Python 3.14. The server tests need the third-party `mcp` package and are skipped, with a message, without it.
- **On Hermes, live runs of the installer.** `python3 -I -B install.py --target hermes --prefix <trial folder>` was run for a dry run (0 files written), an install (three `SKILL.md` files and the manifest), a repeat install (`UNCHANGED` for each skill), an install after one installed skill was edited (it installed `library-curate-alt` and printed `NAME COLLISION`), a plain uninstall (the edited file kept with `KEEP`) and `uninstall --yes` (0 files left). The real output is in [INSTALL.md](INSTALL.md).
- **On Hermes, a live smoke test of the optional server** on 127.0.0.1 with the example library, run by `scripts/smoke-server.sh`, which uses the `mcp` package's own client, not Hermes.
- **On Hermes, in an isolated scratch home** (the variable `HERMES_HOME` pointing at a scratch folder, so the real configuration was not touched): `hermes mcp test` connected to the server through the MCP entry from [SERVER.md](SERVER.md) and listed its five tools, and `hermes hooks test pre_llm_call` ran the hook entry and parsed its output (GROUNDS V25 to V27).
- **Not tested on Hermes:** a live chat session that loads each skill and follows it; a live chat session that calls the server's tools or in which the hook injects context; how Hermes behaves when two skill folders carry the same `name:` line (the `-alt` case); a named profile's skills folder.
- **Not tested anywhere else:** every claim below for Claude Code, Codex and OpenCode, and any platform other than Linux.

## Hermes (tested, as described above)

- Writes each skill to `~/.hermes/skills/<name>/SKILL.md`. The Hermes skills page says: "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." (GROUNDS SK8; page read 2026-12-13.)
- A named profile has its own home folder. The installer writes to the default location only; for a profile, copy the three skill folders by hand into that profile's skills folder. This case is **untested**.
- To confirm a skill is visible to an agent: `hermes skills list`. The installed folder names should appear. (Whether it shows a named profile's skills was not tested.)
- The stock `llm-wiki` skill that this project builds on is described on the Hermes page for it (GROUNDS SK1, SK2). Whether it is bundled or optional in your install: see [ADOPTION.md](ADOPTION.md) C4 and C7.

## Claude Code (untested)

- Writes `~/.claude/skills/<name>/SKILL.md`.
- Checked in docs (2026-12-13): "Personal skills are available across all your projects." The page's table gives the personal location as `~/.claude/skills/<skill-name>/SKILL.md` (GROUNDS T2).
- Not verified: that your Claude Code version accepts these skill files unchanged. It was not run there.

## Codex (untested)

- Writes `~/.codex/library/<name>/SKILL.md`. **Codex does not load these files by itself.**
- Checked in docs (2026-12-13): "In your Codex home directory (defaults to ~/.codex, unless you set CODEX_HOME), Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." (GROUNDS T3.)
- The working step is yours: copy the lines you want from the three files into `~/.codex/AGENTS.md` or a project `AGENTS.md`. No Codex-native skill mechanism was verified.

## OpenCode (untested)

- Writes `~/.config/opencode/library/<name>/SKILL.md`. **OpenCode does not load these files by itself.**
- Checked in docs (2026-12-13): "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." The page lists `~/.config/opencode/AGENTS.md` as the global file (GROUNDS T4).
- Not verified: pointing OpenCode at these files through its configuration. Copy the lines into `~/.config/opencode/AGENTS.md` instead.

## Generic

- Writes `~/library/<name>/SKILL.md` (or under `--prefix`): the same three files, for any assistant. Copy the lines you want into whatever instruction file it reads. Untested on every assistant.

## The server and hook on other tools

The server speaks MCP over HTTP, so any MCP client could in principle call it; none other than the `mcp` package's own client was tried. The hook is written for Hermes's `pre_llm_call` event and payload (GROUNDS HK1 to HK4); other tools have their own hook formats, which this project does not cover.

## What "untested" costs you

If a target's convention has changed, the likely failure is quiet: the files sit where the tool never looks. The tools do not depend on the target; run them by hand as shown in [INSTALL.md](INSTALL.md) step 2 to confirm they work, then fix the wiring.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
