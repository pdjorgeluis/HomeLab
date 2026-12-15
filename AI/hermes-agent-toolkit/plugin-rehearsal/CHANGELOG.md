# Changelog

This file records releases of the plugin-rehearsal page itself, by version. It is not a log of any user's work.

## Unreleased

- **Code half (card A).** `scripts/check.sh` (runs every check; strict mode demands the complete file set); `scripts/doccheck.py` (required files, tested-on sentence, relative links, tag check, destructive-block check, stray files); `scripts/privacy-scan.py` (generic patterns always, a word list only from the file named by `PR_TERMS_FILE`, kept outside the project); their hermetic tests with invented fixtures; `LICENSE` and the notice skeleton.
- **2026-12-14, prose half (card B).** `README.md` and `docs/ADOPTION.md`, `docs/METHOD.md`, `docs/PITFALLS.md`, `docs/GROUNDS.md` and `docs/PRIVACY.md` written against Hermes v0.22.6; the trademark section of `NOTICE.md` completed.
