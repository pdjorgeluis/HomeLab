# Changelog

This file records releases of the change-protocol project itself, by version.
It is not a setup changelog and does not use the entry format described in
`docs/WORKFLOW.md`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## 0.1.0

- The method: one change, one atomic commit, one dated changelog entry, one
  rollback runbook; records are evidence, and mistakes are corrected with a new
  entry.
- `chgcheck.py`, a shape-only checker with rules E1 to E4, C1, C2 and R1 to R5,
  three kinds (`entry`, `changelog`, `runbook`) and exit codes 0, 1 and 2.
- Two unfilled templates that the checker rejects, and a fictional worked
  example (a changelog of four entries and two runbooks) that it accepts.
- Installer with five targets, manifest, `.bak-<timestamp>` backups, dry run and
  uninstall.
- The `change-protocol` skill, written from scratch.
- Privacy scanner and `scripts/check.sh`, which also checks documentation links
  and the tested-on sentence.
- `docs/TARGETS.md`: install locations checked against vendor documentation on
  2026-12-12, with unverified items marked.
- Tested on Hermes only; other targets follow the vendors' documented
  conventions and are untested.
