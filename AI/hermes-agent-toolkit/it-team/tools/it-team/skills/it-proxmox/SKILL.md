---
name: it-proxmox
description: "Use when reading or planning changes on Proxmox VE."
version: 1.0.0
---

# Proxmox VE

This skill helps an operator observe Proxmox VE and plan changes to it. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from the vendor documentation (rows VP, in GROUNDS.md of the it-team page), was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names a Proxmox VE node, cluster, guest (virtual machine or container) or storage.
- A plan touches the host that runs a firewall. That host may be half of the management-path pair: any change to it is T2 at least, however small (see `it-tiers-and-gates`).

Not for settings inside a guest; use the skill for that system.

## Access and least privilege

- **Credential type: an API token** of a user, sent in the HTTP header `Authorization` as `PVEAPIToken=USER@REALM!TOKENID=UUID` (VP2, VP6). The value is returned once, when the token is made (VP5, VP52).
- **Read-only credential: documented.** A token with separate privileges (the default) has only what ACLs give it; its effective permissions are the intersection of user and token (VP3), and never more than its user (VP4). The role `PVEAuditor` "has read only access" (VP8). The vendor's recipe, with its example names: `pveum user token add joe@pve monitoring -privsep 1`, then `pveum acl modify /vms -token 'joe@pve!monitoring' -role PVEAuditor` (VP9). The vendor shows the path `/` for a whole-tree read (VP53); the plan names the paths it needs.
- **Check effective permissions before apply:** `pveum user token permissions <userid> <tokenid>` (VP10, VP11). Tokens can carry an expiry, after which requests are refused (VP12): check it.
- **Write credential:** a second token for apply cards only. Privileges that relate to backups include `VM.Backup` (VP13) and `Datastore.AllocateSpace` (VP14); the plan names what the write token holds.
- **Stored in:** the operator profile's own environment file, as variables the card names, for example `PVE_TOKEN_RO` and `PVE_TOKEN_RW` (each holds the whole header value). Never in a card, log, skill or repository. Keep the header in a file only that user can read, not on a command line (VP16).
- **Limits.** Console endpoints refuse tokens (VP7), so `Console access:` must be a human route. `pvesh` is for root only (VP51); a root shell holds far more than the read token (inference), so the plan states which route observation uses.

## Observe, T0

Over HTTPS with the read token, using GET only: base `https://your.server:8006/api2/json/` (VP15); a node at `/nodes/<node>/status` (VP17); a guest's configuration at `/nodes/<node>/qemu/<vmid>/config` or `/nodes/<node>/lxc/<vmid>/config` (VP24).

On a node, in a root shell (full rights, VP51; `pvesh` calls the API without the HTTPS server, VP18; from the vendor documentation; not run against your version):

- `pvesh get /version` (VP19); `pvesh get /nodes` (VP20); `pvesh get /cluster/resources --type vm --output-format json-pretty` (VP21)
- `qm list` (VP22); `pct list` (VP23); `qm config <vmid>` or `pct config <vmid>` (VP24); `qm status <vmid>` (VP25)
- `pvesm status` (VP26); `pvesm list <STORAGE_ID> --vmid <VMID>` (VP27)
- `pvecm status` (VP28); `pve-firewall status` (VP29; it compiles all rules, so errors show as warnings)

## Restore points

Take one before any write, name it in the plan, and show that it exists.

1. **Guest backup:** `vzdump <vmid> --storage <storage ID> --mode snapshot --remove 0 --protected 1` (form: VP32; `--storage`: VP33; `--protected`: VP35). Backups are full and hold the configuration and all data (VP30); snapshot mode has the least downtime at a small inconsistency risk (VP31). The option `--remove` prunes older backups (VP34); passing 0, so that this run cannot remove an earlier restore point, is this skill's reading. Show it exists: `pvesm list <STORAGE_ID> --vmid <VMID>` (VP27).
2. **Guest snapshot:** `qm snapshot <vmid> <snapname>` (VP40) or `pct snapshot <vmid> <snapname>` (VP41).
3. **The host itself:** the documentation describes no backup of the host. It says copying `/var/lib/pve-cluster/config.db` "could be helpful" in a recovery (VP42): a hint, not a tested procedure. Network changes are staged in `/etc/network/interfaces.new` (VP54).

**What these do not protect.** Device and bind mounts are never backed up (VP37); extra mount points are left out by default (VP38); a protected backup can still be deleted by anyone with write access to the backup storage (VP36); a snapshot lives in the guest's own configuration file (VP39), so (inference) it does not survive losing the guest. No restore point is shown to restore until it has been restored once.

**Restoring** (`qmrestore`, `pct restore`; VP43, forms VP45 and VP46) overwrites a guest (VP44). That is T3: prepare the runbook; the human runs it.

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Take a backup or snapshot of one guest; change a setting of one guest nothing depends on, after a restore point | One system; adds data or is undone by setting it back |
| T2 | Change CPU, memory, disk or network device of a guest others use; stop or start such a guest; change a token or ACL; **any change to the host or guest that is half of the pair** | Several users or services notice; widening access is hard to see; the pair rule lifts it |
| T3 | Change the node's network configuration (VP47); enable the datacenter firewall (VP48, VP49); upgrade or reboot a node; join or remove a cluster node (VP50); restore over an existing guest; delete a guest or storage | Can lock everyone out, is lab-wide, or cannot be undone. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path` and `Management-path pair`: yes for the node or guest that carries a firewall; then a `Reviews` heading with four numbered items.
- `Console access`: a human route (VP7).
- Objective: node name, VMID, guest name.
- Restore point: the backup volume or snapshot name, the storage ID, and how its existence is shown.
- Blast radius: guests on the node, guests that depend on this one, and the cluster, since configuration reaches every node (VP50).
- Backout: numbered; the first step does not depend on what changes; any restore is a T3 runbook.
- Verification and Steps: exact calls, one change per node at a time, dependency order.
- Credentials: the variable names, and the write token's effective permissions read by a T0 card.

## Verify

After an apply, re-read with the read token: the guest configuration and status, `/cluster/resources` before and after (VP21), `pve-firewall status` if firewall settings were touched (VP29), and that the backup is still listed. Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- A root shell outranks any token; a read-only token does not limit it.
- `vzdump` has an option that prunes older backups (`--remove`, VP34); read its default for your version before relying on it.
- Tokens expire (VP12): test the write token in the T0 card, not at apply time.
- A wrong network configuration may render a node inaccessible (VP47). Enabling the firewall blocks traffic to all hosts by default (VP49).

Last checked against vendor documentation: 2026-12-13; product version Proxmox VE 9.3.1 (VP1: the Administration Guide and the pveum, pvesh and vzdump pages; the API wiki page prints no version); commands not run against your version.
