# Changelog

This file records releases of the code-team project itself, by version. It is not a log of any user's work.

Newest entries come first.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Unreleased

- **Prose half, part two (card B2).** The seven craft skills `code-recon`, `code-build`, `code-rootcause`, `code-refactor`, `code-worktree`, `code-verdict` and `code-probe` in `tools/code-team/skills/`, which make nine skills in all; `docs/SKILLS.md` (one section per skill and how they hand off along a lane); GROUNDS row CM18 (the git commands the skills show, run on a scratch repository); README links to `docs/SKILLS.md`.
- **Prose half, part one (card B1).** `README.md`; `docs/ADOPTION.md` (the fit guide, with the decision table and the ladder), `docs/METHOD.md`, `docs/OPERATIONS.md`, `docs/ROLES.md`, `docs/GROUNDS.md` (the Hermes rows, the absence searches and the register of enforcement claims), `docs/INSTALL.md`, `docs/AGENT-INSTALL.md`, `docs/PRIVACY.md`, `docs/TARGETS.md`; the four role charters in `tools/code-team/templates/roles/`; the `card-body.md` and `lanes.md` templates; the skills `code-lead-lanes` and `code-lead-spec`.
- **Code half (card A).** `tools/code-team/codecheck.py` (shape-only checker for recon, build, verdict and gate records), its fixtures and tests; `install.py` (discovers `tools/code-team/skills/*/SKILL.md`); `scripts/check.sh`; `scripts/privacy-scan.py` (word list read from the file named by `CODE_TERMS_FILE`, kept outside the project); the unfilled record templates; an invented worked example.
