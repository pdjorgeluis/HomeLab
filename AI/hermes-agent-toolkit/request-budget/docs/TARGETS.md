# Targets: where the installer puts things, and what is verified

**Abstract.** The installer supports four assistant CLIs plus a generic fallback, and installs three skills per target, each in its own folder. **Tested on Hermes only; other targets follow vendors' documented conventions and are untested.** For each target this page says what the installer writes, which vendor page backs the location, and which claims I could not verify. "Verified in docs" means *the vendor's documentation said so when I read it on 2026-12-13*; it never means I ran the tool on that CLI. Re-check the links: vendors change their conventions.

| Target | Skills go to (home-relative) | Tested by us | Location checked in vendor docs |
|--------|------------------------------|--------------|---------------------------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | **yes** | yes |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | untested | yes |
| `codex` | `.codex/request-budget/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `opencode` | `.config/opencode/request-budget/<name>/SKILL.md` | untested | partly: only the `AGENTS.md` location |
| `generic` | `request-budget/<name>/SKILL.md` | untested | not applicable |

`<name>` is `request-budget`, `request-budget-claude` and `request-budget-capped-tier`, or `<name>-alt` when the first name is taken by a different skill. The manifest `.rb-manifest.json` always goes to `~/.local/share/request-budget` (or `$XDG_DATA_HOME/request-budget`); with `--prefix DIR`, every path above and the manifest are under DIR. The measuring tool and the example are not installed; they run from the code folder.

## What "tested" means here

- **Everything, on Linux:** the measuring tool, the installer and the privacy scanner have unit tests, and `bash scripts/check.sh` runs them with `HOME` and the `XDG_*` variables pointed at temporary folders. They use no network and never touch your real home directory. All of this was run on Linux with Python 3.14.
- **On Hermes, live checks of the installer.** I ran `python3 -I -B install.py --target hermes --prefix <trial folder>` for a dry run (0 files written), for an install (three `SKILL.md` files and the manifest), for an install when a different `request-budget` skill was already there (it installed `request-budget-alt` and printed `NAME COLLISION`), for an install with `--yes` over a different file (the old file kept as `.bak-<timestamp>`), and for `--uninstall` (the installed files removed, the other skill and the `.bak-` copy left). I also ran `hermes chat --help`, `hermes prompt-size --help`, `hermes logs --help` and `hermes --version` (v0.22.6) to check the Hermes statements in [WORKFLOW.md](WORKFLOW.md).
- **Not tested on Hermes:** a live model session that loads each skill and follows it; how Hermes behaves when two skill folders carry the same `name:` line (the fallback case); the Hermes profile case.
- **Not tested anywhere else:** every claim below for Claude Code, Codex and OpenCode.

## Hermes (tested, as described above)

- Writes each skill to `~/.hermes/skills/<name>/SKILL.md`. Hermes's documentation says all skills live in `~/.hermes/skills/` and that a skill is a folder with a `SKILL.md` carrying `name` and `description` in its frontmatter (docs read 2026-12-13: https://hermesagent.com/docs/user-guide/features/skills; the address https://hermes-agent.nousresearch.com/docs redirected there).
- Hermes shows each skill to the assistant as a name and description and loads the body on demand (same page, "Progressive Disclosure").
- A skill can be preloaded for one session: `hermes chat -s request-budget` (from `hermes chat --help`: "Preload one or more skills for the session"; the flag was read, not run with a model).
- Profiles: Hermes can keep a separate data root per profile. The installer writes to the default location only; for a profile, copy the three skill folders by hand into that profile's skills folder. This case is **untested**.

## Claude Code (untested)

- Writes `~/.claude/skills/<name>/SKILL.md`.
- Verified in docs (2026-12-13): personal skills live in `~/.claude/skills/<skill-name>/SKILL.md`. <https://code.claude.com/docs/en/skills>
- Not verified: that your Claude Code version accepts these skill files unchanged. I did not run it there.

## Codex (untested)

- Writes `~/.codex/request-budget/<name>/SKILL.md`. **Codex does not load these files by itself.**
- Verified in docs (2026-12-13): Codex reads `AGENTS.md` from its home directory (`~/.codex`, or `$CODEX_HOME`; `AGENTS.override.md` wins if present) and from the project, walking from the repository root down. <https://learn.chatgpt.com/docs/agent-configuration/agents-md>
- The working step is yours: copy the lines you want from the three files into `~/.codex/AGENTS.md` or a project `AGENTS.md`. I did not verify any Codex-native skill mechanism.

## OpenCode (untested)

- Writes `~/.config/opencode/request-budget/<name>/SKILL.md`. **OpenCode does not load these files by itself.**
- Verified in docs (2026-12-13): OpenCode reads a global `AGENTS.md` from `~/.config/opencode/AGENTS.md` and project `AGENTS.md` files. <https://opencode.ai/docs/instructions/>
- Not verified: pointing OpenCode at these files through its configuration file. Copy the lines into `~/.config/opencode/AGENTS.md` instead.

## Generic

- Writes `~/request-budget/<name>/SKILL.md` (or under `--prefix`): the same three files, for any assistant. Copy the lines you want into whatever instruction file it reads. Untested on every assistant.

## What "untested" costs you

If a target's convention has changed, the likely failure is quiet: the files sit where the assistant never looks. The measuring tool does not depend on the target; run it by hand as shown in [INSTALL.md](INSTALL.md) step 4 to confirm it works, then fix the wiring.
