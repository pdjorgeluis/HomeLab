# PLAN Let the invented proxy reach the wiki backend through the firewall

Tier: T2
Executor: operator-network
Window: Tuesday evening, outside the quiet hours the human named, with the human reachable
Management path: yes
Management-path pair: yes
Console access: the serial console of hv-alpha, recorded in lab/network-map.md, reachable by the human
Approval: granted by Example Human 2026-11-09

This change touches rtr-alpha, one half of the management-path pair (rtr-alpha and the host hv-alpha that runs it). Any change to either is T2 at least, however small.

## Objective
One new rule on rtr-alpha lets proxy-alpha (192.0.2.80) reach the wiki backend on nas-alpha (192.0.2.20) on one named port, and nothing else.

## Restore point
Export of the full rtr-alpha configuration taken just before the change, saved as lab/restore/2026-11-10-rtr-alpha-config.xml, plus a snapshot of the rtr-alpha virtual machine on hv-alpha taken by the human or by an operator with that right. To restore, import the export or roll back the snapshot.

## Blast radius
rtr-alpha only, and only the one rule list entry; the rule is placed below the existing rules so no earlier rule changes meaning. If the rule is wrong, proxy-alpha may reach one more port than intended; if the apply fails half way, rtr-alpha may need the console.

## Backout
1. Disable the new rule on rtr-alpha and apply the change.
2. Confirm the existing rules behave as before: the human can still reach rtr-alpha and dns-alpha answers.
3. If rtr-alpha is unreachable, use the serial console of hv-alpha and import the exported configuration.
4. If that fails, roll the rtr-alpha snapshot back from hv-alpha.

## Verification
From proxy-alpha, reach the wiki backend on the named port. From proxy-alpha, confirm one other port on nas-alpha is still refused. Confirm the human can still reach the rtr-alpha console page.

## Steps
1. Read the rule list on rtr-alpha and record it in the apply record.
2. Add one rule: source 192.0.2.80, destination 192.0.2.20, one named port, placed last.
3. Apply the change on rtr-alpha and read the rule list again.
4. Run the three verification probes from proxy-alpha.

## Reviews
1. The lead's checklist: tier, restore point, backout, console access and window are present and agree.
2. An independent plan review by a reviewer who did not write the plan.
3. A dry-run review of the exact calls and objects the operator will touch: the one rule on rtr-alpha and nothing else.
4. The human's approval, given above, and the human is reachable during the window.
