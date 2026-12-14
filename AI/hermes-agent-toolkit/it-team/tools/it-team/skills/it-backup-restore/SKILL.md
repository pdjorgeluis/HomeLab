---
name: it-backup-restore
description: "Use when planning backups and restore tests across systems."
---

# Backup and restore tests

This skill helps an operator decide what to back up per kind of system, write a backup report (T0), run a restore TEST into scratch space (T1), and prepare a real restore over live data as a runbook (T3). It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Commands named below come from vendor documentation where cited (rows VP, VT, VH, VK, VU and VB in GROUNDS.md of the it-team page); they were not run against your version. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card names backup policy, a backup report, a restore test, or a restore over live data for any lab system: hypervisor guests, storage, containers, home automation, Linux hosts.
- Before any T2/T3 change covered by the other product skills, this skill's restore point tells the operator what was saved and how its existence was shown.

Not for backing up end-user devices outside the lab; not for disaster recovery outside this method.

## Access and least privilege

- **Credentials:** per system, following that system's skill (Proxmox token VP3-VP4; TrueNAS key VT5-VT6; Docker daemon access VK2-VK4; Home Assistant token VH2-VH3; Ubuntu sudo VU12). Two-token pattern per operator profile: one read-only where documented, one write for apply cards only (see `it-tiers-and-gates`).
- **Read-only credential:** per product — Proxmox documented (VP8), TrueNAS documented (VT2), Docker not documented (VK21), Home Assistant unknown (VH16), Ubuntu unknown (VU16). Where unknown, the plan says "unknown".
- **Stored in:** the operator profile's own environment file, as variable names the card names, for example `BACKUP_REPORT_PATH` and `SCRATCH_TARGET`. Never secret values.
- **Limits.** A backup report changes nothing; it only lists artifacts. A restore test must never write over production. A real restore over live data is T3: prepare the runbook; the human runs it.

## Observe, T0 — the backup report

The backup report is a read-only record produced by a T0 card: it names every system, the artifact taken per kind, where it is stored, when taken, and how existence was shown. It does not back up or restore anything.

| kind | what to back up (per kind of system) | how existence is shown |
|------|--------------------------------------|------------------------|
| hypervisor guest | guest configuration + all data (full backup, VP30) | `pvesm list <STORAGE_ID> --vmid <VMID>` (VP27) |
| storage pool / datasets | pool config and dataset settings (VT15-VT16); ZFS snapshots are read-only point-in-time copies (VT17) | `pool.snapshot.query` (VT9); ls of config download directory |
| container named volumes | volume contents tarred to a host directory (VK14-VK15) | `ls -l` of backup.tar; `tar tf` |
| home automation | controller settings + history; external databases excluded (VH9-VH10) | ls of `backups/` folder (VH9) |
| Linux host | /etc via etckeeper (VU1-VU3); package state | `sudo etckeeper vcs log /etc` (VU3) |

Example report row: `kind=hypervisor-guest; system=lab-node-1; artifact=/mnt/backup/vzdump-qemu-101.vma.zst; stored=/mnt/backup; taken=2026-12-13; shown by pvesm list backup --vmid 101 (VP27)`. Log files are rebuilt, not backed up (VH10).

## Restore points

Name one before any change that has one; this skill's product rows already state what they do not protect: Proxmox snapshots live in the guest config file (VP39) and do not survive losing the guest (reading); device and bind mounts are never backed up (VP37); TrueNAS rollback is dangerous and breaks replication (VT18); boot environments cover the boot pool only (VT21, VT25); Docker volume tars capture file contents at tar time only (reading); etckeeper covers /etc only (reading).

## What is T1, T2 and T3 for this skill

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Generate the backup report; verify every listed artifact exists and is readable | Read-only; nothing changes |
| T1 | Restore TEST: restore one guest snapshot into scratch with a new VMID and `--unique` (VP45); clone one TrueNAS snapshot to a new dataset instead of rolling back production (VT19); untar one Docker volume backup into a scratch container (VK15 reading) | Touches only scratch; original untouched |
| T2 | Schedule or change a periodic snapshot task (VT28); change backup destinations | Several systems notice; changing what is protected |
| T3 | Real restore over live data: `qmrestore`/`pct restore` over an existing guest overwrites it (VP44); Home Assistant restore overwrites the parts chosen (VH12); TrueNAS dataset rollback loses data written after the snapshot (VT18) | Destructive, can lose data. Prepare the runbook; the human runs it |

## Restore TEST (T1) — isolation precaution

1. Choose the artifact from the backup report (T0 output; read-only).
2. Restore into scratch space only: new VMID/dataset/container name, never the original's identifiers. Proxmox `--unique` assigns a unique random ethernet address and does not adopt the guest uid of the backup; `--start 0` (default) keeps the VM stopped (VP45). TrueNAS: clone to a new dataset (VT19). Docker: untar into a fresh container (VK15).
3. **Isolation:** the restored copy must NOT join the production network — change addresses, MACs and credentials first, verify, then decide (VB2, VB5).
4. Verify the restore worked in scratch (boot, mount, read a file), then destroy the scratch copy. Nothing in this skill runs on production.

## Real restore over live data (T3)

A real restore over live data is T3: prepare the runbook; the human runs it. The runbook names: the artifact, the target system, the overwrite consequence (VP44, VH12, VT18), the backout, and verification. The human executes it while reachable; the agent never does.

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- Objective: kind of system, system name, artifact from the report.
- Restore point: the report path and the artifacts it names (VB6 example rows).
- Blast radius: systems restored, services depending on them, users of their data.
- Backout: numbered; first step independent of the change.
- Verification and Steps: artifact exists (T0), restore test in scratch passed (T1), human runbook approved (T3).
- Credentials: per-system variable names only (per that system's skill).

## Verify

For a backup report (T0): re-list each artifact and confirm readability matches the report. For a restore test (T1): confirm the scratch copy booted/mounted and was destroyed; confirm production was untouched. Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- A backup that has never been restored is not shown to restore (method rule).
- Encryption keys (Home Assistant, VH13) and secret seeds (TrueNAS config, VT16) are needed to restore; keep them separate from backups.
- Restoring over live data overwrites; test into scratch first (VB3).
- A restored copy on the production network can conflict (MAC, addresses, licenses): isolate first (VB5).
- What vendors do not document is still a gap: Docker host-level rollback, Proxmox host backup, Home Assistant external databases (VH10, reading).

Last checked against vendor documentation: 2026-12-13; product versions per cited rows: Proxmox VE 9.3.1 (VP1), TrueNAS SCALE 25.10 latest 25.10.8 (VT1), Docker Engine 29.10.2 (VK1), Home Assistant 2026.12.x (VH1), Ubuntu Server 26.04 LTS (VU1); commands not run against your version.

This skill states what it does NOT do: it does not run backups, run restores, touch production originals during a test, or approve anything.
