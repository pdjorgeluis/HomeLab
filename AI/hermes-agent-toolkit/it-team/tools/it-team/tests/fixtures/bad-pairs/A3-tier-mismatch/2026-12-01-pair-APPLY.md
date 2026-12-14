# APPLY Add one invented DNS rewrite

Plan: 2026-12-01-pair-PLAN.md
Tier: T1
Executed by: operator-example
Restore point: Export of the invented DNS filter settings, taken before the change.

## Executed
- Added the rewrite -> result: accepted.
- Queried the name -> result: answer matches.

## Post-state
The rewrite exists and nothing else changed.

## Live re-check
Queried again after a minute; same answer.

## Deviations
None.
