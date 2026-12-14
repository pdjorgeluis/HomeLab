---
name: it-zero-trust-access
description: "Use when observing or planning Twingate remote access."
---

# Twingate zero-trust access

This skill helps an operator observe Twingate and plan changes to remote access for a lab. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from Twingate's own documentation (rows VZ, in GROUNDS.md of the it-team page), was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names a Twingate remote network, connector, resource, group, user or sign-in policy.
- Twingate may be part of how a person reaches the lab (the client, the connector and the sign-in path). Any change to the sign-in policy, the identity provider, or the last working connector touches the management path: treat it as T2 at least, and tell the lead whether it touches the management-path pair (see `it-tiers-and-gates`).

Not for workloads inside a resource; use the skill for that system.

## Access and least privilege

- **Credential type: an API token** for the Admin API, sent in the request header `X-API-KEY` (VZ3). Tokens are generated in Settings > API > Generate Token (VZ4).
- **Read-only credential: documented.** Each API token gets a permission level when created; "Read only ... Read access to everything the API exposes" (VZ5). Read & Write adds creating, updating and deleting; Read, Write & Provision adds generating connector tokens and service keys (VZ6). Grant each token the lowest level it needs (VZ6).
- **Check before write:** tokens can be disabled and re-enabled after generation (VZ4); requests from outside a token's allowed ranges fail authentication (VZ7); Twingate throttles reads at 60 and writes at 20 per minute, returning 429 otherwise (VZ8).
- **Write credential:** a second token for apply cards only. Admin Console role changes (viewer/devops/etc.) are blocked when a limited role lacks permission (VZ10).
- **Stored in:** the operator profile's own environment file, as variable names the card names, for example `TWINGATE_API_TOKEN_RO` and `TWINGATE_API_TOKEN_RW` (whole header values). Never in a card, log, skill or repository.
- **Limits.** The vendor documents no customer-run export, backup or restore of Twingate configuration (users, groups, resources, remote networks, connectors, policies): vendor-side daily backups cover Twingate's own database only (VZ15, VZ24). Read-only state dumps via the API are this project's inference, not a documented procedure. A connector token can manage connectors (VZ6); treat the connector's access and refresh tokens as secrets and keep them out of source control (VZ25).

## Observe, T0

Over HTTPS with the read token, POST only to `https://<subdomain>.twingate.com/api/graphql/` (VZ3):

- `curl -X POST "https://<subdomain>.twingate.com/api/graphql/" -H "X-API-KEY: ..." -H "Content-Type: application/json" -d '{"query": "{ remoteNetworks(first: 10) { edges { node { id name } } } }"}'` (VZ3) — lists remote networks (read).
- GraphQL introspection for the schema (VZ2).
- `docker exec twingate-connector ./connectord --version` on the connector host (full host access; VZ21) — connector version.
- `twingate-connectorctl health` (systemd) or `docker ps` (Docker; health shows under Status, VZ19) — connector health, which only reports whether the service runs, not connectivity to Twingate (VZ20).

## Restore points

Take one before any write; name it in the plan; prove it exists.

1. **State dump (T0):** GET-like GraphQL reads of remote networks, resources, groups and users with the read token (VZ3). Save the JSON: it is this project's inference as a restore point, not a documented Twingate procedure (VZ24).
2. **Terraform state (inference):** if the lab manages Twingate through the vendor's Terraform provider (VZ2), the committed state file plus the provider version is the restore point; the provider docs are outside this page's quotes.
3. **Connector pair:** at least two connectors per remote network so one can be taken down while users keep access (VZ14).

**What these do not protect.** There is no documented customer backup of Twingate configuration to restore from (VZ24); if the Admin Console state is lost, re-creating remote networks, resources and groups by hand is the only documented route. State dumps do not capture connector host OS state.

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Add one resource to an existing group rule for a host nothing else depends on; change one resource's address | One resource; undone by removing it |
| T2 | Change group membership or access expiration; add or move one connector; upgrade one connector in a redundant pair (VZ16); change an allowed range on a write token (VZ7) | Several users or services notice; the pair rule lifts connector work |
| T3 | Change the sign-in policy or identity provider; delete or replace the last connector; change a write token's level | Can lock everyone out or cut the management path. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes for sign-in policy, IdP, connector or resource changes that alter how a person reaches the lab; `Management-path pair`: yes for the connector host or the sign-in path if either is half of the pair; then four numbered `Reviews`.
- `Console access`: a human route to the connector host (not a token; console endpoints and tokens are separate concerns here).
- Objective: subdomain, remote network or resource name, group.
- Restore point: the state-dump file or Terraform state path, and how its existence is shown (ls of the file).
- Blast radius: the remote network, its connectors, every group using the changed resource, and users signed in through the changed policy.
- Backout: numbered; first step independent of the change; any token deletion or connector removal is a T3 runbook.
- Verification and Steps: one change per remote network at a time; exact GraphQL calls; the write token's effective permissions read by a T0 card (VZ6).

## Verify

After an apply, re-read with the read token: remote networks and the changed resource/group, connector health (`docker ps` Status or `twingate-connectorctl health`, VZ19-VZ20), and that no 429 throttling appeared (VZ8). Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- Anyone reaching the Docker daemon can run any Docker command (VK2 analog read from Docker docs; Twingate connector hosts are normal Linux hosts).
- The docker group grants root-level privileges on the connector host (VK3).
- Token level too low makes apply calls fail with 401/403; check allowed ranges before apply (VZ7).
- Updating a connector temporarily disconnects it; update one at a time in a redundant pair (VZ16); keep the same access and refresh tokens (VZ17); each connector needs its own unique token pair (VZ18).
- No config backup exists to fall back on (VZ24).

Last checked against vendor documentation: 2026-12-13; product version Connector changelog newest entry 1.98.0 (9 Dec 2026; Twingate Admin API is SaaS, no on-prem version printed by the docs pages read, VZ1); commands not run against your version.

This skill states what it does NOT do: it does not run connectors, change sign-in policy, manage tokens, back up Twingate configuration, or approve anything.
