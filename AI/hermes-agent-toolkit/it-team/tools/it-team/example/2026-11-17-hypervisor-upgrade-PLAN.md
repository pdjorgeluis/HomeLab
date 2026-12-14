# PLAN Upgrade the invented hypervisor, run by the human

Tier: T3
Executor: human
Window: a Saturday morning the human chooses, with nobody depending on the lab
Management path: yes
Management-path pair: yes
Console access: the physical console of hv-alpha, in the same room as the human
Approval: pending

This plan is prepared by an agent and run by the human. hv-alpha is one half of the management-path pair (with rtr-alpha); its failure locks everyone out. No apply record exists until the human has run it.

## Objective
hv-alpha runs the next supported release of its hypervisor software and every virtual machine, including rtr-alpha, starts again by itself.

## Restore point
Backups of every virtual machine on nas-alpha, each one restored once to a scratch name to prove it opens, and an export of the hv-alpha configuration kept off the machine. The human holds the installation medium of the current release.

## Blast radius
Everything in the lab, for the length of the upgrade: DNS, the proxy, storage access and the firewall all stop while hv-alpha restarts.

## Backout
1. If hv-alpha does not come back, boot from the installation medium of the current release.
2. Reinstall, then import the exported configuration.
3. Restore rtr-alpha first from its backup on nas-alpha, then the remaining virtual machines in dependency order.
4. Check each service from the console before leaving the room.

## Verification
Every virtual machine is running; rtr-alpha forwards traffic; dns-alpha answers; proxy-alpha serves one page; nas-alpha lists its datasets.

## Steps
1. The agent prepares the runbook with the exact order and reads the vendor notes for the release.
2. The human takes or checks the backups and the configuration export.
3. The human stops the virtual machines in reverse dependency order and runs the upgrade at the console.
4. The human starts the virtual machines in dependency order and runs the verification list.

## Reviews
1. The lead's checklist: the runbook, restore points, console access and window are present and agree.
2. An independent plan review by a reviewer who did not write the plan.
3. A dry-run review of the runbook against the real inventory: every system and every order of start-up named.
4. The human's approval, which stays pending until the human has read the runbook.
