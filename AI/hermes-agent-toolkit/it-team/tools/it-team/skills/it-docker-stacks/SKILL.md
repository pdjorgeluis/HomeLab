---
name: it-docker-stacks
description: "Use when observing or planning Docker Compose stacks."
---

# Docker Compose stacks

This skill helps an operator observe Docker and plan changes to Compose stacks. It is text that a model reads: it enforces nothing, runs nothing and holds no credential. Every command below comes from Docker's own documentation (rows VK, in GROUNDS.md of the it-team page), documents Docker Engine 29.10.2 (2026-12-10), was not run against your version, and should be tried first on something you can afford to lose. It does not grant a tier, record an approval or run a destructive step. Writing steps are steps of an approved APPLY card, never of a plain request.

## When to use

- A card of mode observe, plan or apply names a Compose project, service, container, image, volume or network.
- A stack may carry the DNS filter, proxy or access connector other systems reach: classify changes by what depends on the stack (see `it-tiers-and-gates`). Docker itself may be part of how a person reaches the lab (the daemon socket).

Not for what runs inside a container; use the skill for that system.

## Access and least privilege

- **Credential type: access to the Docker daemon** — the local Unix socket `/var/run/docker.sock` or a TLS endpoint (VK2 analog). Docker's out-of-the-box authorization model is all or nothing: any user with permission to access the daemon can run any Docker client command (VK2).
- **Read-only credential: not documented.** None of the Docker Engine pages read names a read-only credential, role or token for the daemon; read-only appears only for mounts (VK21 reading). The docker group grants root-level privileges on the host (VK3), and TLS keys give root access to the machine hosting the daemon (VK4). Treat daemon access as root-equivalent and do not split it into read/write tokens.
- **Write credential:** the same daemon access, used only for approved apply cards. (Docker documents no separate write credential either.)
- **Stored in:** no credential variable is needed for local socket access; if a card names a remote endpoint, the variable holds the endpoint address, never a secret value.
- **Limits.** Authorization plugins can add granular policies but are operator-built (VK2 reading). This skill does not cover Docker Hub or registry credentials; those are unrelated to observing or changing a local stack.

## Observe, T0

Against the local Docker daemon (read commands):

- `docker compose ls` — lists running Compose projects (VK5 analog on the ls page).
- `docker compose ps [SERVICE...]` — lists containers for a Compose project, with current status and exposed ports (VK5).
- `docker compose logs [OPTIONS] [SERVICE...]` — displays log output from services (VK6).
- `docker compose config [OPTIONS] [SERVICE...]` — renders the actual data model to be applied on the Docker Engine; merges -f files, resolves variables, expands short notation (VK7).
- `docker container ls` — lists containers (VK8); `docker container inspect [OPTIONS] CONTAINER` — displays detailed information (VK9).
- `docker volume ls` — lists all volumes known to Docker (VK11); `docker volume inspect [OPTIONS] VOLUME` — returns information about a volume (VK12).
- `docker system df` — shows disk space used by the daemon (VK13); `docker system info` — system-wide information about the installation (VK10); `docker version` — component version numbers (VK analog on the version page).
- `docker image ls [OPTIONS] [REPOSITORY[:TAG]]` — lists top-level images (VK analog on the image page).

## Restore points

Take one before any write; name it in the plan; prove it exists.

1. **Compose file and environment:** the `compose.yaml` (or `docker-compose.yml`) plus any `.env` is the deployable state (VK20). `docker compose config` shows what will actually be applied (VK7). Commit the resolved output with the plan as evidence of the restore point; the file set itself is restored by copying it back — Docker documents no compose-level rollback command (VK18 reading).
2. **Volume backup:** tar the volume contents into a host directory (VK14): launch a helper container with `--volumes-from` and mount `/backup`, then `tar cvf /backup/backup.tar /dbdata`. Restore: untar into a fresh container's volume (VK15). Show it exists: `ls -l` of the tar file and `tar tf` of its contents.
3. **Image pinning:** record image digests used by the stack; `docker compose pull` pulls service images without starting containers (VK analog on the pull page).

**What these do not protect.** Volume backups capture file contents only at tar time; a running database may be mid-write (coordinate with the application skill). Named volumes survive `docker container rm` unless `down -v` removes them (VK17); `docker volume prune` removes all unused volumes (VK16), and `docker compose down -v` removes named volumes declared in the compose file (VK17). A container's writable layer is lost when the container is removed; back it up separately if it holds state (inference).

## What is T1, T2 and T3 for this product

| Tier | Example | Reason |
|------|---------|--------|
| T1 | Pull a new image tag for one service; restart one stack nothing else depends on (`docker compose pull`, `docker compose up -d`) | One stack; old image remains available |
| T2 | Change `compose.yaml` (ports, environment, volumes); add or remove one service others call; change a stack others depend on; any stack carrying the DNS, proxy or access connector | Several services notice; compose changes are not applied by `restart` (VK18) |
| T3 | `docker compose down -v` (removes named volumes, VK17); delete a volume in use is refused (VK19); replace the stack or change the daemon socket access | Can delete data or break access paths. Prepare the runbook; the human runs it |

## Plan checklist

Use the fields of `templates/plan.md`:

- `Tier`, `Executor` (a profile; for T3 `human`), `Window`, `Approval`.
- `Management path`: yes if the stack carries the lab's management address (proxy, DNS, connector) or the host it runs on is half of the pair; then four numbered `Reviews`.
- `Console access`: how a person reaches the Docker host if the network breaks.
- Objective: project name, compose file path, service names.
- Restore point: the commit holding compose.yaml/.env, the `docker compose config` output, volume tar path; how each is shown (ls, tar tf).
- Blast radius: every service in the project, stacks that link to it, users of its published ports.
- Backout: numbered; first step independent of the change; any volume deletion is T3.
- Verification and Steps: exact compose commands; one stack at a time; dependency order for start/stop; the changed compose file rendered by `docker compose config` before apply.

## Verify

After an apply, re-read: `docker compose ps`, `docker compose logs`, `docker volume inspect` for changed volumes, `docker system df`, and `docker compose config` against the applied file (VK5-VK7, VK10-VK13). Write what you saw under Live re-check; anything that differs goes under Deviations, and you stop.

## Pitfalls

- `docker compose restart` does not apply compose-file changes (VK18).
- `down -v` deletes named volumes (VK17); `docker volume rm` refuses a volume in use (VK19).
- Daemon access is root-equivalent (VK2-VK4); a "read-only" operator cannot be enforced by Docker alone.
- Image digests change under a mutable tag; pin digests or record them before apply (inference).

Last checked against vendor documentation: 2026-12-13; product version Docker Engine 29.10.2 (release notes, VK1); commands not run against your version.

This skill states what it does NOT do: it does not run containers, edit compose files, remove volumes, back up data, or approve anything.
