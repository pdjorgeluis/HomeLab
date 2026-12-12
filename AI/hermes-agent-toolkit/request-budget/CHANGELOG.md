# Changelog

This file records releases of the request-budget project itself, by version. It is not a session log and does not record per-session measurements.

Tested on Hermes only; other targets follow vendors' documented conventions and are untested.

## 0.1.0

- The method, in plain words: nine habits that cut round-trips (the core skill), a Claude subscription-plan section, and a free-tier section for caps on speed or messages.
- Three installable skills, one folder each under `tools/request-budget/skills/`: `request-budget`, `request-budget-claude`, `request-budget-capped-tier`. Each says in plain words when to load it; none claims to be switched on by provider or model.
- `docs/WORKFLOW.md` carries the method in full, the measuring tool, a worked example, and a Grounds section: every Anthropic claim with its page, access date (2026-12-13) and the sentence relied on, and every Hermes statement with the command run or the page read.
- `reqcount.py`, a standard-library measuring tool that reads a Hermes `agent.log` as it is: it finds `API call #N:` anywhere in a line, separates the interleaved sessions by the first bracketed id before it (key `(none)` when there is none), starts a new session at a call numbered `#1` under one id, and reads the cache field with or without square brackets. It also has malformed-line tolerance, cache-read share, write calls and large-input detection. Two synthetic examples with exact expected output: `examples/reqcount-sessions.log` (call lines only) and `examples/real-format.log` (real line shape, two interleaved sessions).
- Installer with five targets, a manifest, `.bak-<timestamp>` backups, dry run, uninstall, and a per-skill name fallback (`<name>-alt`) when a different skill already has the name. The installer copies the skills only; the tool stays in the code folder.
- A synthetic worked-example log that the tool measures and reports on.
- Privacy scanner and `scripts/check.sh`, which also checks documentation links and the tested-on sentence.
- `docs/TARGETS.md`: install locations checked against vendor documentation on 2026-12-13, with unverified items marked.
- Known limits: the `-alt` copy keeps `name: request-budget` inside its file; the log-line shape was checked against Hermes v0.22.6 only, and a different version may print the lines differently.
- Tested on Hermes only; other targets follow vendors' documented conventions and are untested.
