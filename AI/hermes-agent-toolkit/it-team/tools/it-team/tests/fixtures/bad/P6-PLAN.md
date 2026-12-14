# PLAN Add one invented DNS rewrite

Tier: T2
Executor: operator-example
Window: any weekday, outside the quiet hours the human named
Management path: no
Management-path pair: yes
Approval: granted by Example Human 2026-12-01

## Objective
Make one invented name resolve on the invented lab.

## Restore point
Export of the DNS filter settings, saved as the file named in the apply record.

## Blast radius
One name on one invented DNS filter; nothing else resolves differently.

## Backout
Delete the rewrite, then query the name again; a person could follow this at 2 a.m.

## Verification
Query the name and read the answer.

## Steps
1. Add the rewrite on the invented DNS filter.
2. Query it.

## Reviews
1. Lead checklist.
2. Independent plan review.
3. Dry-run review.
