# APPLY Point wiki.lab.example.com at the invented proxy

Plan: 2026-11-03-dns-rewrite-PLAN.md
Tier: T1
Executed by: operator-dns
Restore point: Export of the dns-alpha settings saved as lab/restore/2026-11-03-dns-alpha-settings.yaml before the change.

## Executed
- Read the rewrite list on dns-alpha -> result: two entries, neither for wiki.lab.example.com.
- Added the rewrite wiki.lab.example.com to 192.0.2.80 -> result: accepted, three entries now.
- Asked dns-alpha for wiki.lab.example.com and for www.example.com -> result: 192.0.2.80 and the usual answer.

## Post-state
Three rewrite entries on dns-alpha; the new one is the only difference from the exported settings.

## Live re-check
Asked again fifteen minutes later: the same answers, and the query log shows no errors for either name.

## Deviations
None.
