# PLAN Point wiki.lab.example.com at the invented proxy

Tier: T1
Executor: operator-dns
Window: Tuesday evening, outside the quiet hours the human named
Management path: no
Management-path pair: no

## Objective
The name wiki.lab.example.com resolves to 192.0.2.80 (proxy-alpha) for every client of dns-alpha.

## Restore point
Export of the dns-alpha settings taken just before the change and saved in the runbooks repository as lab/restore/2026-11-03-dns-alpha-settings.yaml. To restore, import that export.

## Blast radius
One name on one DNS filter. Clients that already cache the old answer keep it until it expires. Nothing else on dns-alpha changes.

## Backout
1. Delete the rewrite for wiki.lab.example.com on dns-alpha.
2. Ask dns-alpha for the name; it must no longer answer with 192.0.2.80.
3. If anything else looks different, import the exported settings.

## Verification
Ask dns-alpha for wiki.lab.example.com and read the answer. Ask for one other name that was resolving before and confirm it still resolves.

## Steps
1. Read the current rewrite list on dns-alpha and record it in the apply record.
2. Add one rewrite: wiki.lab.example.com to 192.0.2.80.
3. Ask dns-alpha for the name and for one unrelated name.
