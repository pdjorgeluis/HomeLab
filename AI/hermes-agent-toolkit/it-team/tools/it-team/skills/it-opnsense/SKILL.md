---
name: it-opnsense
description: "Use when reading or planning changes on OPNsense."
version: 1.0.0
---

# OPNsense

This skill helps an operator observe an OPNsense firewall and plan changes to it. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command and claim below comes from the vendor documentation (rows VO, in GROUNDS.md of the it-team page) and was not run against your version; try it first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names an OPNsense firewall.
- A plan touches rules, interfaces, routes, firmware or the configuration of a firewall. A firewall is often half of the management-path pair: if yours is, any change to it is T2 at least, however small (see `it-tiers-and-gates`).

## Access and least privilege

- **Credential type: an API key and secret** of a local user (VO2). The secret can be downloaded once; make one key per application (VO3). Keys are made in the user manager (VO4). The key is the user name and the secret the password of HTTP basic authentication (VO12).
- **Read-only credential: not documented.** The pages describe privileges as grants to parts of the interface (VO7), matched to address patterns (VO6), and say nothing of a read-only privilege or one limited to GET (VO39; a reading of what the pages leave out). Do not assume the verbs split read from write: POST "creates new data, updates existing data or executes an action" (VO8), yet the interface reads a search grid with POST (VO9) while the reference table lists the same search as GET (VO10).
- **What follows.** Do not assume the two-token pattern. The plan says "unknown" for a read-only credential and names the privileges the key's owner holds, which show as "Effective Privileges" in the user manager (VO5); no API call that lists them was found in the pages read. This page mandates no workaround.
- **Stored in:** the operator profile's own environment file, as variables the card names, for example `OPNSENSE_KEY_RO` and `OPNSENSE_SECRET_RO` (and `_RW` for a write key). Never in a card, log, skill or repository.

## Observe, T0

The address form is `https://<host>/api/<module>/<controller>/<command>/...` (VO11), with the key and secret as basic authentication. The vendor's curl sample switches off certificate checking with `-k` (VO14): do not copy that.

From the vendor documentation; not run against your version:

- `GET /api/core/firmware/info` (VO16). The status address is `/api/core/firmware/status` (VO13), but the reference table lists it as POST (VO15) while the sample sends no data: the verb is unclear, so try it in a card that may fail.
- `GET /api/firewall/filter/search_rule` (VO20) lists only what the Firewall ‣ Automation plugin manages: the page says rules not visible there "will not be returned by the API" (VO18) and that the module has "no relation" to the rules of the core system (VO17). The manual says Firewall Rules provides API support (VO19) and the API page says plugin rules are injected into the standard firewall (VO40): the pages disagree. Treat API output as a partial list and compare it with the rule overview in the interface, which shows every rule that applies to an interface, group or floating section (VO21).

## Restore points

Take one before any write, name it in the plan, and show that it exists.

1. **Configuration backup:** System ‣ Configuration ‣ Backups (VO23). Protect it with a password (VO24). The API reference lists `GET core backup download $host,$backup=null` (VO29); its parameters are not explained, so it is untested.
2. **History:** older versions of the settings can be viewed and downloaded (VO28). "Revert to this backup" restarts no services; a reboot might be needed for a clean state (VO27).
3. **Snapshot (ZFS only):** a fallback boot option for risky work (VO30). It needs ZFS; UFS does not work (VO31). The documented workflow names it `known-good` (VO32) and a roll back needs a reboot (VO33).
4. **A virtual firewall** can also use the hypervisor's snapshots (VO34); see `it-proxmox`.

**What these do not protect.** A configuration restore does not apply the backup's console settings by default (VO26). Restore the complete configuration; partial restores are less safe (VO25). A revert restarts nothing (VO27), so the running state may differ until a reboot. A backup holds sensitive data (VO24). With the web interface down, a roll back needs the boot menu, and a box without VGA needs the serial console (VO35). No restore point is shown to restore until it has been restored once.

**Restoring a configuration, rolling back a snapshot or resetting to defaults (VO38):** T3. Prepare the runbook; the human runs it.

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Only when the firewall is not half of the pair: one rule that narrows access for one test host | One system, small blast radius, undone by removing the rule |
| T2 | Add, change, disable or move one rule, then apply it; install a minor update (VO36); revert one history entry. **Any change at all when the firewall is half of the pair** | Every user behind the firewall notices; the pair rule lifts the tier |
| T3 | A major upgrade, which installs offline with no web or SSH server (VO37); restore a configuration or roll back a snapshot; reset to defaults; change an interface address or route that the management path uses without console access | Can lock everyone out and cannot be watched. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes for a rule, route, address or tunnel that a person or agent uses. `Management-path pair`: yes if this firewall is half of it; then a `Reviews` heading with four numbered items.
- `Console access`: how a person reaches the firewall when web and SSH are down: the console menu, VGA or the serial console (VO35, VO37).
- Restore point: which of the four above, its name, where it is, and how its existence is shown.
- Blast radius: interfaces, networks and users behind each rule. Rules match in order and the default inbound policy is block (VO22).
- Steps: the exact calls or interface pages. A change made through the firewall API is staged until `apply` reloads the firewall (VO41); the call is `/api/firewall/filter/apply` (VO42). Say whether apply is a separate step and when it runs.
- Credentials: the variable names, the key owner's privileges, and "unknown" for read-only.

## Verify

After an apply, read the rule overview in the interface (VO21) and any API listing, and compare them with the plan. Test from a client behind the firewall that the traffic the plan allows passes and the traffic it blocks does not, and that the console route still works. Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- The pages disagree on verbs (VO10, VO15) and on what the firewall API reaches (VO17, VO19). Do not use a verb as a read-only test.
- A staged change is not live until applied (VO41); applying reloads the firewall.
- The pages print no product version, so a command may not exist on your release.

Last checked against vendor documentation: 2026-12-13; product version OPNsense 26.7 series (VO1: the newest on the Releases page; the documentation pages print no version); commands not run against your version.
