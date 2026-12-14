# Changelog

This file records releases of the watchdog page itself, by version. It is not a log of any user's work.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Unreleased

- **Code half (card A).** `scripts/check.sh` (runs every check; strict mode demands the complete file set); `scripts/doccheck.py` (required files, tested-on sentence, relative links, tag check, stray files); `scripts/privacy-scan.py` (generic patterns always, a word list only from the file named by `WD_TERMS_FILE`, kept outside the project); their hermetic tests; `LICENSE` and this notice skeleton.
- **Prose half (card B).** `README.md` and `docs/` follow.
- 2026-12-14: **Prose.** `README.md` and `docs/` (`ADOPTION.md`, `ARMING.md`, `INCIDENT.md`, `GROUNDS.md`, `PRIVACY.md`) describe the public repository at commit 8d47ca7; the names and trademarks section of `NOTICE.md` is completed.
