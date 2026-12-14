---
name: it-home-assistant
description: "Use when observing or planning Home Assistant automation."
---

# Home Assistant

This skill helps an operator observe Home Assistant and plan changes to home automation. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from Home Assistant's own documentation (rows VH, in GROUNDS.md of the it-team page), documents the 2026.12.x series, was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names a Home Assistant entity, automation, integration, user, API token or backup.
- Home Assistant may act on locks, alarms or heating: changes to those automations are T2 at least (see `it-tiers-and-gates`). The controller itself may be part of how a person reaches the lab if automations gate access.

Not for devices or services integrated into Home Assistant; use the skill for that system.

## Access and least privilege

- **Credential type: a long-lived access token** in the `Authorization: Bearer` header on every REST request (VH2). Tokens are created on the profile under Security; for a script, create one there (VH3).
- **Read-only credential: undocumented.** The REST docs name three built-in groups — Administrators, Users, Read only — and say endpoints return only what the user may read (VH16), but the pages read do not say how to assign the Read only group or how it limits a token, so read-only status is "unknown" and the plan must say "unknown" (VH16 reading). Endpoints that need an administrator are marked Admin (VH4).
- **Check before write:** read the token's group membership first; assume any token can reach Admin-marked endpoints unless shown otherwise (VH4, VH16).
- **Write credential:** a second token for apply cards only.
- **Stored in:** the operator profile's own environment file, as variable names the card names, for example `HA_TOKEN_RO` and `HA_TOKEN_RW` (whole header values). Never in a card, log, skill or repository.
- **Limits.** Reading logs requires administrator rights (VH15); reading states needs no admin flag (VH7). Home Assistant versions are printed in API responses (version key, VH5); the docs banner names the 2026.12.x series (VH1).

## Observe, T0

Against `http://<host>:8123/api/` with the bearer token (VH2):

- `GET /api/` — returns `{"message": "API running."}` (VH2/VH5).
- `GET /api/config` — core configuration: location, units, time zone, version, loaded components (VH5).
- `GET /api/core/state` — whether core is running and whether a database migration is in progress (VH6).
- `GET /api/states` — all states the user may read (VH7).
- Admin-marked (do not use with a read-only token): `POST /api/config/core/check_config` (checks configuration.yaml, returns valid/invalid; VH8).

## Restore points

Take one before any write; name it in the plan; prove it exists.

1. **Home Assistant backup:** encrypted by default, stored as a compressed archive file (.tar), locally by default (Settings > System > Backups; VH9). Create manually: Settings > System > Backups > Backup now > Manual backup (VH11). Show it exists: list the backups folder (`backups/` of the configuration directory for Container installs; `/backup` on Home Assistant OS, VH9).
2. **What a backup does not contain:** log files, caches, the `.cache` folder, older backup files, and — on another system — an external MariaDB or PostgreSQL database (VH10). Back up those separately where the lab uses them (inference).
3. **Encryption key:** restores need the key from the backup emergency kit (VH13); keep the key with the report, not with the backup file (inference).

**What these do not protect.** A backup does not include live device states or external databases; restoring overwrites the parts you choose (VH12). Test restores into scratch, never on production (see `it-backup-restore`).

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Change one scene with no safety role; edit one automation that only notifies | One automation; undone by editing it back |
| T2 | Change an automation that acts on a lock, alarm or heating; change an integration's configuration; add or remove one integration | Safety-relevant or several users notice |
| T3 | Restore the controller from a backup (VH12); update Home Assistant itself (prepare a backup first, VH14); replace the controller | Can lose device control or lock people out. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes if automations gate physical access to the lab or the controller host is half of the pair; then four numbered `Reviews`.
- `Console access`: how a person reaches the controller if the network breaks (local UI, SSH, console).
- Objective: entity/automation/integration name, controller host.
- Restore point: backup file name and folder, and how existence is shown (ls of backups folder, VH9).
- Blast radius: every automation using the changed entity, users of the dashboard, integrations depending on the changed service.
- Backout: numbered; first step independent of the change; any restore is T3.
- Verification and Steps: exact REST calls (`GET /api/states`, VH7); one integration at a time; check core state before and after (VH6).

## Verify

After an apply, re-read with the token: `GET /api/config` (version, VH5), `GET /api/core/state` (VH6), `GET /api/states` for the changed entities (VH7). Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- Restore overwrites the chosen parts of the current system (VH12); the encryption key is required (VH13).
- Before updating Home Assistant itself, prepare a backup (VH14).
- Read-only status is unknown (VH16): do not build a two-token plan on an assumed read-only token.
- Logs are administrator-only (VH15); a read-only token cannot fetch them.

Last checked against vendor documentation: 2026-12-13; product version Home Assistant 2026.12.x series (docs banner, VH1; version key in /api/config responses, VH5); commands not run against your version.

This skill states what it does NOT do: it does not call services, edit automations, create or restore backups, update the controller, or approve anything.
