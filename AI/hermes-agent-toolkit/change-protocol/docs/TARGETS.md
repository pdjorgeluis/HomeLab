# Targets: where the installer puts things, and what is verified

**Abstract.** The installer supports four assistant CLIs plus a generic
fallback. **Tested on Hermes only; other targets follow the vendors' documented
conventions and are untested.** For each target this page says what the
installer writes, which vendor page backs the location, and which claims we
could not verify. "Verified in docs" means *the vendor's documentation said so
when we read it on 2026-12-12*; it never means we ran the tool on that CLI.
Re-check the links: vendors change their conventions.

| Target | Writes (home-relative) | Kind | Tested by us | Location checked in vendor docs |
|--------|------------------------|------|--------------|---------------------------------|
| `hermes` | `.hermes/skills/change-protocol/SKILL.md` | skill | **yes** (see below) | yes |
| `claude-code` | `.claude/skills/change-protocol/SKILL.md` | skill | untested | yes |
| `codex` | `.codex/change-protocol.md` | snippet | untested | partly (see below) |
| `opencode` | `.config/opencode/change-protocol.md` | snippet | untested | partly (see below) |
| `generic` | `change-protocol-AGENTS.md` | snippet | untested | not applicable |

The checker, templates and example always go to
`~/.local/share/change-protocol` (or `$XDG_DATA_HOME/change-protocol`, or
`--prefix DIR`, in which case every path above is under DIR). A *skill* is read
by the assistant by itself; a *snippet* is a file you copy lines from into your
own instruction file. The installer never edits an existing instruction file.

## What "tested" means here

- **Everything, on Linux:** the checker, the installer and the privacy scanner
  have unit tests, and `bash scripts/check.sh` runs them with `HOME` and the
  `XDG_*` variables pointed at temporary folders. They use no network and never
  touch your real home directory. All of this was run on Linux with Python 3.14.
  Windows is not supported.
- **On Hermes, one live check.** On 2026-12-12 the installer was run with
  `--target hermes` against a throwaway home folder, and a Hermes command line
  was then pointed at a throwaway data root there (a fresh `HERMES_HOME`, so no
  real configuration was involved). `hermes skills list` showed a
  `change-protocol` row with source `local`, trust `local` and status
  `enabled`. Uninstalling removed the skill file again.
- **Not tested on Hermes:** a live model session that loads the skill and
  follows it, the slash command Hermes documents for installed skills, and
  Hermes profiles with their own skills folders.
- **Not tested anywhere else:** every claim below for Claude Code, Codex and
  OpenCode.

## Hermes (tested, as described above)

- Writes the skill to `~/.hermes/skills/change-protocol/SKILL.md`. The
  installer fills in the install folder's path inside it.
- Verified in docs (2026-12-12): Hermes keeps skills in `~/.hermes/skills/`;
  each skill is a folder with a `SKILL.md` whose frontmatter needs a `name` and
  a `description`; the assistant sees each skill as a name and description and
  loads the body on demand; every installed skill is also available as a slash
  command named after it. The skill's frontmatter here has exactly `name` and
  `description`. <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>
- Profiles: Hermes can keep a separate data root per profile. The installer
  writes to the default location only; for a profile, copy
  `SKILL.md` by hand into that profile's skills folder (and replace the
  install-folder placeholder in it with the real path). This case is
  **untested**.
- Reference: <https://hermes-agent.nousresearch.com/docs>

## Claude Code (untested)

- Writes `~/.claude/skills/change-protocol/SKILL.md`.
- Verified in docs (2026-12-12): personal skills live in
  `~/.claude/skills/<skill-name>/SKILL.md`; a skill is a directory with a
  `SKILL.md` holding YAML frontmatter and instructions; Claude uses it when
  relevant or when you type `/<skill-name>`. Frontmatter limited to `name` and
  `description` is within the open Agent Skills fields the page lists.
  <https://code.claude.com/docs/en/skills>
- Not verified: that your Claude Code version accepts our skill file unchanged.
  We did not run it there.

## Codex (untested)

- Writes `~/.codex/change-protocol.md`, a snippet. **Codex does not load this
  file by itself.**
- Verified in docs (2026-12-12): Codex reads `AGENTS.md` from its home
  directory (`~/.codex`, or `$CODEX_HOME`; `AGENTS.override.md` wins if present)
  and from the project, walking from the repository root down.
  <https://learn.chatgpt.com/docs/agent-configuration/agents-md>
- The working step is yours: copy the lines you want from the snippet into
  `~/.codex/AGENTS.md` or a project `AGENTS.md`. We did not verify any
  Codex-native skill mechanism, so none is shipped (not verified).

## OpenCode (untested)

- Writes `~/.config/opencode/change-protocol.md`, a snippet. **OpenCode does
  not load this file by itself.**
- Verified in docs (2026-12-12): OpenCode reads a global `AGENTS.md` from
  `~/.config/opencode/AGENTS.md` and project `AGENTS.md` files, and falls back
  to `CLAUDE.md` where there is no `AGENTS.md`.
  <https://opencode.ai/docs/instructions/>
- Verified in docs (2026-12-12): OpenCode also discovers skills in
  `~/.config/opencode/skills` and, for compatibility, in `~/.claude/skills` and
  `~/.agents/skills`. <https://opencode.ai/docs/skills> So a `claude-code`
  install may be seen by OpenCode too. The instructions page documents the
  environment variable `OPENCODE_DISABLE_CLAUDE_CODE=1` to skip `.claude`
  skills. We did not test any of this.
- Not verified: pointing OpenCode at the snippet through its configuration
  file. Copy the lines into `~/.config/opencode/AGENTS.md` instead.

## Generic

- Writes `~/change-protocol-AGENTS.md` (or under `--prefix`): the same
  snippet, for any assistant that reads an `AGENTS.md`-style file. Copy the
  lines you want. Untested on every assistant.

## What "untested" costs you

If a target's convention has changed, the likely failure is quiet: the file sits
where the assistant never looks. The checker does not depend on the target; run
it by hand as shown in [INSTALL.md](INSTALL.md) step 3 to confirm it works,
then fix the wiring.
