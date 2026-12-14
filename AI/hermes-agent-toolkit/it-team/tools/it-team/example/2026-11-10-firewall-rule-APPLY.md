# APPLY Let the invented proxy reach the wiki backend through the firewall

Plan: 2026-11-10-firewall-rule-PLAN.md
Tier: T2
Executed by: operator-network
Restore point: Configuration export lab/restore/2026-11-10-rtr-alpha-config.xml and a virtual machine snapshot of rtr-alpha taken by the human before the change.

## Executed
- Read the rule list on rtr-alpha -> result: nine rules, none for 192.0.2.80 to 192.0.2.20.
- Added one rule from 192.0.2.80 to 192.0.2.20 on the named port, placed last -> result: saved, not yet applied.
- Applied the change on rtr-alpha -> result: ten rules, the human confirmed the console page still answers.
- Ran the three verification probes from proxy-alpha -> result: backend reachable on the named port, another port refused, console page reachable.

## Post-state
Ten rules on rtr-alpha. The new rule is the only difference from the exported configuration.

## Live re-check
Read the rule list again twenty minutes later and asked dns-alpha for one name: both as expected, no new log errors on rtr-alpha.

## Deviations
None. The window was kept and the human stayed reachable.
