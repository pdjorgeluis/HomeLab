# Targets

Where each supported assistant keeps skills, and what was verified for each.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

| Target | Skills go to (home-relative) | Tested here | Location checked in docs |
|--------|------------------------------|-------------|--------------------------|
| `hermes` | `.hermes/skills/<name>/SKILL.md` | yes | yes |
| `claude-code` | `.claude/skills/<name>/SKILL.md` | untested | yes |
| `codex` | `.codex/library/<name>/SKILL.md` | untested | partly |
| `opencode` | `.config/opencode/library/<name>/SKILL.md` | untested | partly |
| `generic` | `library/<name>/SKILL.md` | untested | not applicable |

`<name>` is `mcp-fit`, `mcp-provision`, or `<name>-alt` when the name is taken by a different file. The manifest `manifest-mcp-stack.json` goes under the same root as the skills; with `--prefix DIR`, every path above and the manifest are under DIR.

The skills were not copied into any other target's location here; the convention for each target was read in its documentation (checked in docs) but the files were not placed or loaded there, so those rows are untested.

## What "tested" means here

- **On Hermes:** `python3 -I -B install.py --target hermes --prefix <trial folder>` was run for a dry run (0 files written), an install (2 `SKILL.md` files and a manifest), a repeat install (`UNCHANGED` for each skill), an install after one installed skill was edited (it installed `<name>-alt` and printed `NAME COLLISION`), a plain uninstall (the edited file kept with `KEEP`) and `uninstall --yes` (0 files left). `sha256sum ~/.hermes/config.yaml` and the sizes of every `~/.hermes/profiles/*/config.yaml` were unchanged before and after.
- **Not tested on Hermes:** a live chat session that loads each skill and follows it; how Hermes behaves when two skill folders carry the same `name:` line (the `-alt` case); a named profile's skills folder.
- **Not tested anywhere else:** every claim below for Claude Code, Codex and OpenCode, and any platform other than Linux.

## The skills on other tools

The skills are plain-text advice; nothing in them is Hermes-specific except the folder they go to. For Claude Code, Codex and OpenCode they are placed per the vendor's documented convention and then it is the adopter's job to point the assistant at them (for example, copying the skill text into the instruction file the assistant reads).

## What "untested" costs you

If a target's convention has changed, the likely failure is quiet: the files sit where the tool never looks. The tools do not depend on the target; run them by hand (README) to confirm they work, then fix the wiring.
