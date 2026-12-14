---
name: it-linux-host
description: "Use when observing or planning an Ubuntu Linux host."
---

# Ubuntu Linux host

This skill helps an operator observe an Ubuntu host and plan changes to it. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from Ubuntu's own documentation (rows VU, in GROUNDS.md of the it-team page), documents Ubuntu Server 26.04 LTS ("resolute"), was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names an Ubuntu host, its packages, services, users, network configuration, disks or firewall.
- A host may run the firewall, DNS, proxy or connector other systems reach: changes to the host are T2 at least when it is half of the management-path pair, however small (see `it-tiers-and-gates`).

Not for workloads inside containers or VMs on the host; use the skill for that system.

## Access and least privilege

- **Credential type: an SSH key** appended to `~/.ssh/authorized_keys` for a non-root user, plus `sudo` for changes (VU12 analog on the OpenSSH page). Ubuntu documents no read-only SSH account, restricted shell or read-only sudo rule: a search of the pages read found none (VU16 reading). Treat any sudoer as root-equivalent.
- **Read-only credential: unknown.** No page read names a read-only user or credential; observation commands listed below are normal user commands where the docs show them without sudo, and sudo commands where they require it (VU16).
- **Check before write:** read what the non-root user can see first; use sudo only for the approved step.
- **Write credential:** sudo on the host, used only for approved apply cards. Never embedded in a card.
- **Stored in:** the operator profile's own environment file, as variable names the card names, for example `LINUX_HOST_USER` and `LINUX_HOST_SUDO` (the variable holds the user name or a flag, never a password or key value). The SSH private key never enters a card, log, skill or repository.
- **Limits.** `netplan try` (automatic rollback of network changes) is not documented by the pages read (VU16). Ubuntu Server docs cover several releases; examples shown are 26.04 LTS (VU1 reading).

## Observe, T0

- `apt list --upgradable` — shows packages that can be upgraded immediately (VU4).
- `systemctl status <unit>` — service state, e.g. apache2, chrony, ssh (VU5).
- `journalctl -u <unit>` — logs for a unit, e.g. openvpn (VU5).
- `netplan status -a` — online state, DNS addresses, interfaces (VU6).
- `resolvectl status` — resolver state per link (VU6).
- `lsb_release` / `/etc/os-release` — release identification (VU7).
- `df -h` — disk space (VU9); `lsblk -f` — filesystems and LUKS partitions (VU10).
- `sshd -T | grep <key>` — inspect effective sshd config after editing, before restarting (VU12).
- `timedatectl status` — time synchronisation state (VU14).
- `systemctl --failed` — failed units (VU5 reading on status output).
- `if [ -f /run/reboot-required ]; then ... fi` — a release upgrade will say a reboot is needed when this file exists (VU13).

## Restore points

Take one before any write; name it in the plan; prove it exists.

1. **etckeeper:** `sudo apt install etckeeper` initializes /etc under git and commits on package installs (VU1). Changes are committed daily by default; commit manually with a message before a change: `sudo etckeeper commit "Reason for configuration change"` (VU2). Show it exists: `sudo etckeeper vcs log /etc` (VU3). Covers /etc only — not data, databases or home directories (inference).
2. **LVM snapshot:** if the host uses LVM, `sudo lvcreate --snapshot --name lv_snapshot --size 5g foo/bar` snapshots a logical volume (VU10). Watch: the snapshot only stores changed blocks and fills up (VU10 reading).
3. **Backup:** Ubuntu documents backup utilities (shell scripts, rsnapshot, bacula) in its Backups guide; copy what must be backed up per kind of system (see `it-backup-restore`). The docs do not document a host-level rollback command (inference).

**What these do not protect.** etckeeper commits /etc only; a failed network change can still lock you out before the next commit. LVM snapshots consume pool space and are not backups off the host.

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Install one package nothing else depends on; change one service's local setting after an etckeeper commit | One package; undo by removing it |
| T2 | Change `/etc/netplan/*.yaml` and `sudo netplan apply` (validate with `sudo netplan generate` first, VU6); change sshd config and validate with `sshd -t` before `systemctl restart ssh` (VU12); enable/change `ufw` rules (`sudo ufw allow 22`, `sudo ufw enable`, VU15) | Network or access changes can cut reach; the pair rule lifts host changes |
| T3 | Change disks or the boot process; `do-release-upgrade` (VU13); resize or replace a pool | Can prevent boot or lock everyone out. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes if the host carries the lab's management address (SSS, DNS, proxy, connector) or is half of the pair; then four numbered `Reviews`.
- `Console access`: how a person reaches the host if the network breaks (IPMI, serial console, physical).
- Objective: host name, file or service being changed.
- Restore point: the etckeeper commit hash, snapshot name, or backup path; how existence is shown (`etckeeper vcs log`, `lvdisplay`, ls).
- Blast radius: every system using this host as gateway, DNS, NTP or package mirror; users of its services.
- Backout: numbered; first step independent of the change (e.g. keep a second session open before changing sshd or netplan); any disk or boot change is T3.
- Verification and Steps: exact commands; one host at a time; dependency order for stop/start; `sshd -t` before touching SSH (VU12).

## Verify

After an apply, re-read: `systemctl status` for changed services, `journalctl -u` for errors, `netplan status -a` / `resolvectl status` after network changes, `df -h` for space, `apt list --upgradable` to confirm intended packages remain pending (VU4-VU9). Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- `netplan apply` over SSH can break the very session carrying it; validate with `netplan generate` first and keep console access ready (VU6).
- `sshd -t` validates config before restarting sshd (VU12); losing SSH can mean losing reach.
- `do-release-upgrade` reboots and only upgrades to the next major release after the first point release; back up all data first (VU13).
- `ufw enable` can drop existing sessions; allow SSH first (VU15).
- No read-only credential exists to split observation from change (VU16).

Last checked against vendor documentation: 2026-12-13; product version Ubuntu Server 26.04 LTS ("resolute", tutorial apt output, VU1); commands not run against your version.

This skill states what it does NOT do: it does not edit files, restart services, change the network, back up anything, or approve anything.
