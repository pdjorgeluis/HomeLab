# Changelog

This file records releases of the it-team project itself, by version. It is not a log of any user's work.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Unreleased

- **Code half (card A).** `tools/it-team/plancheck.py` (shape-only checker for plan and apply records; rules P1 to P9, A1 to A6, S1), its fixtures (one bad fixture per rule) and tests; `install.py` (discovers `tools/it-team/skills/*/SKILL.md`; manifest, dry run, uninstall, `-alt` fallback); `scripts/check.sh`; `scripts/privacy-scan.py` (word list read from the file named by `IT_TERMS_FILE`, kept outside the project); the unfilled templates `plan.md` and `apply.md`; an invented worked example (one T1 plan and apply, one T2 plan and apply with a management-path pair, one T3 plan for a human).
- **Prose half, first part (card B1).** `README.md`; the guides `docs/ADOPTION.md` (fit guide with a decision table, a minimal first step and a ladder), `docs/METHOD.md`, `docs/OPERATIONS.md` and `docs/ROLES.md`; `docs/PRODUCTS.md` (the table, with no rows yet); `docs/GROUNDS.md` (the Hermes rows, with the `--help` text of every Hermes command named); `docs/INSTALL.md`, `docs/AGENT-INSTALL.md`, `docs/PRIVACY.md` and `docs/TARGETS.md`; the six role charters and the templates `card-body.md`, `decision-request.md`, `tier-table.md` and `runbooks-readme.md`; and the four method skills `it-tiers-and-gates`, `it-lead-routing`, `it-operator-card` and `it-team-fit`. The nine product skills and their rows in `docs/PRODUCTS.md` and `docs/GROUNDS.md` follow.
- Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
