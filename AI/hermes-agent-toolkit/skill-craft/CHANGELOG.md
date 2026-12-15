# Changelog

This file records releases of the skill-craft page itself, by version. It is not a log of any user's work.

Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

## Unreleased

- **Code half (card A).** `tools/skill-craft/skillcheck.py` (one-file read-only checker, rules SK1 to SK9 and split mode SP1); `scripts/check.sh` (runs every check; strict mode demands the complete file set); `scripts/doccheck.py` (required files, tested-on sentence, relative links, tag check, stray files); `scripts/privacy-scan.py` (generic patterns always, a word list only from the file named by `SC_TERMS_FILE`, kept outside the project); their hermetic tests and invented fixtures; `LICENSE` and the notice skeleton.
- **Prose half (card B).** `README.md` and `docs/` follow.
- 2026-12-14: **Prose.** `README.md` and `docs/` (`ADOPTION.md`, `PRACTICES.md`, `CHECKER.md`, `GROUNDS.md`, `PRIVACY.md`) describe the checker and five small habits as a proposal, with sources read on 2026-12-14 against Hermes v0.22.6; the names and trademarks section of `NOTICE.md` is completed.
