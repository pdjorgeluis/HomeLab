---
name: it-truenas
description: "Use when observing or planning TrueNAS SCALE storage."
---

# TrueNAS SCALE

This skill helps an operator observe TrueNAS and plan changes to storage. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from TrueNAS's own documentation (rows VT, in GROUNDS.md of the it-team page), documents TrueNAS SCALE 25.10 (Goldeye), was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names a TrueNAS pool, dataset, zvol, share, service, user, API key or boot environment.
- TrueNAS may hold lab backups and the state other systems depend on; classify pool, dataset and permission changes by what depends on them (see `it-tiers-and-gates`).

Not for workloads running inside apps or VMs on TrueNAS; use the skill for that system.

## Access and least privilege

- **Credential type: a user-linked API key** for the JSON-RPC 2.0 over WebSocket API (VT5). Keys are created on the User API Keys screen; TrueNAS displays the key string only once (VT4); keys are revocable and can expire on a preset date (VT3). A compromised key gives API access as the associated user even with 2FA (VT6): treat it as password-equivalent.
- **Read-only credential: documented.** The predefined Readonly Admin role "can monitor the system but not make changes to settings" (VT2); READONLY_ADMIN is the minimum role for UI access and expands into every *_READ role (VT24). A read-only key is therefore a key linked to a Readonly Admin user — this combination is this project's reading of two vendor statements, not a vendor-named credential type.
- **Check effective permissions:** `midclt call privilege.query` lists roles at runtime (VT14); `midclt call system.info` requires READONLY_ADMIN (VT7); `pool.query` requires POOL_READ; `pool.snapshot.query` requires SNAPSHOT_READ (VT8-VT9).
- **Write credential:** a second key for apply cards only. `pool.snapshot.create` needs SNAPSHOT_WRITE; `config.save` needs FULL_ADMIN (VT10, VT15).
- **Stored in:** the operator profile's own environment file, as variable names the card names, for example `TRUENAS_API_KEY_RO` and `TRUENAS_API_KEY_RW` (whole key strings). Never in a card, log, skill or repository.
- **Limits.** The REST API is removed in TrueNAS 27; the WebSocket API and `midclt` are the documented route (VT11). Keys and passwords are one-way hashes, so a restored config without the secret seed cannot read encrypted fields (VT16).

## Observe, T0

Against the local TrueNAS WebSocket endpoint (`core.ping` example: `{ "jsonrpc": "2.0", "id": 1, "method": "system.info", "params": [] }`, VT12):

- `midclt call system.info` (version, uptime; requires READONLY_ADMIN, VT7).
- `midclt call pool.query` (pool state; requires POOL_READ, VT8).
- `midclt call pool.snapshot.query` (snapshot list; requires SNAPSHOT_READ, VT9).
- `midclt call usage.gather` from shell via SSH or console (VT14) — read-only usage statistics.
- The web UI as Readonly Admin: Datasets, Storage Dashboard, Snapshots screens (VT2).

## Restore points

Take one before any write; name it in the plan; prove it exists.

1. **ZFS snapshot:** `pool.snapshot.create` on a dataset or zvol (VT10); snapshots are read-only point-in-time copies (VT17); periodic snapshot tasks automate them (VT28). Show it exists: `pool.snapshot.query` (VT9).
2. **System configuration download:** `config.save` with `secretseed: true` (VT15). Full administrative access only; includes accounts, networking, shares, storage configuration, system settings and data protection tasks (VT16). Download before updates (VT22). The download itself is a write needing FULL_ADMIN — plan it under the write credential.
3. **Boot environment:** ZFS snapshots of the boot pool that the system can boot into; updates create one automatically before applying (VT21). Covers the boot pool only, not attached storage pools (VT21, VT25).

**What these do not protect.** Rollback of a dataset is dangerous and breaks replication tasks (VT18); prefer cloning a snapshot to a new dataset for restore tests (VT19). Deleting a dataset deletes its snapshots (VT20). Boot environments do not back up storage pools or apps (VT21, VT25).

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Take a snapshot of one dataset; add one SMB/NFS share on a new dataset nothing else mounts | One dataset; undo by removing the share |
| T2 | Change dataset permissions or quotas; change a share; edit one replication task; any pool change when TrueNAS is half of the management-path pair | Several services or users notice; the pair rule lifts it |
| T3 | Delete a pool or dataset (VT26); roll back a dataset (VT18); upgrade TrueNAS major versions (VT22); change the boot pool | Lab-wide, destructive, or can prevent boot. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes for the TrueNAS host if it carries the lab's management address or the pair's other half; then four numbered `Reviews`.
- `Console access`: how a person reaches TrueNAS if the network path breaks (UI over LAN or physical console).
- Objective: pool/dataset name, TrueNAS host.
- Restore point: snapshot name or config file path, and how existence is shown (`pool.snapshot.query`, VT9; ls of download dir).
- Blast radius: shares, apps and VMs using the dataset; users of the share service; replication targets.
- Backout: numbered; first step independent of the change; any restore over live data is a T3 runbook.
- Verification and Steps: exact `midclt` calls; one change per pool at a time; the write key's roles read by a T0 card (VT14).

## Verify

After an apply, re-read with the read key: `pool.query`, `pool.snapshot.query`, `system.info` (VT7-VT9), and the changed share/service state in the UI as Readonly Admin. Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- Rollback destroys data written after the snapshot and fails replication (VT18).
- `config.save` needs FULL_ADMIN and must include the secret seed or encrypted fields become unreadable (VT15-VT16).
- A read-only key limits what the key can call, but the associated user's own rights still apply (VT6).
- Restoring over live data overwrites; test into scratch first (VT19 reading).
- Updating TrueNAS restarts the system; save the config with the secret seed first (VT22).

Last checked against vendor documentation: 2026-12-13; product version TrueNAS SCALE 25.10 (Goldeye), latest 25.10.8 (software status, VT1); commands not run against your version.

This skill states what it does NOT do: it does not create snapshots, change pools, restore data, back up anything, or approve anything.
