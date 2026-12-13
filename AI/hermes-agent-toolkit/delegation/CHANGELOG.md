# Changelog

This file records releases of the delegation project itself, by version. It is not a log of any user's work.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## 0.1.0

- **The proposal, in three parts.** Part A, the card contract between a coordinator and a lead (`docs/CONTRACT.md`): three layers, analyze before acting, the self-contained card, the Execution line (`solo`, `team`, `team (lane: <name>)`) set by the coordinator and final for the lead, independent verification, two ways in for the human, notifications and bounded waiting. Part B, leads and their teams (`docs/TEAMS.md`): obeying or choosing the Execution, example roles and lanes, cards in a lane as a chain, the gate and a capped fix loop, and a short variant organised by domain. Part C, adoption fit (`docs/ADOPTION.md`): what the system assumes and costs, when it helps and when it does not, an eight-question decision table with three outcomes, a read-only inspection list, a minimal first step with a ladder of increments, how to adopt without breaking an existing setup, and the honest limits. Everything is a proposal; every name, role and number is a changeable default.
- **Three skills,** one folder each under `tools/delegation/skills/`: `delegation-coordinator`, `delegation-lead` and `delegation-fit` (a read-only assessment that changes nothing). Each says in plain words when to load it; none claims to be switched on by provider or model.
- **`cardcheck.py`,** a standard-library checker for the shape of card and gate files (rules D1 to D5 and G1), with offline unit tests and one bad fixture per rule. It checks shape only.
- **Templates and worked examples:** unfilled card and gate templates and a decision-table template (the checker rejects the first two on purpose), and three invented examples that pass: a solo card, a team card and a gate.
- **Installer** with five targets, a manifest named `manifest-delegation.json`, dry run, uninstall, and a per-skill name fallback (`<name>-alt`) when a different file already has the name; `--uninstall` keeps a file edited after install unless `--yes` is given.
- **Privacy scanner and `scripts/check.sh`.** The scanner holds no word list; it reads one from a file kept outside the project. `check.sh` also checks documentation links and the tested-on sentence.
- **`docs/GROUNDS.md`:** every outside claim with its page, access date (2026-12-13) and a quoted sentence, and every Hermes command statement with the command that was run and its first lines. `docs/TARGETS.md` lists install locations checked against vendor documentation on the same date, with unverified items marked.
- **Known limits:** tested on Hermes only; no test drives a live board, lead or lane of cards; the `-alt` copy of a skill keeps its original `name:` line inside; there is no measurement of the benefit of this way of working; the numbers in the documents are defaults.
- Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
