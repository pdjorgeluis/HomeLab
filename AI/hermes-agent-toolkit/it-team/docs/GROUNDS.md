# Grounds

**Abstract.** This page lists every outside claim the project relies on, with the page it comes from, the date the page was read (2026-12-13) and a sentence quoted from it, and every statement about a Hermes command with the `--help` text it rests on. The Hermes rows are here now; the rows for each vendor's product documentation are added with its product skill. What the pages establish is what their authors wrote; none of them measures this project. Where a needed sentence could not be quoted, the row says "paraphrase" and names the page section instead, and a few statements are marked as this project's own reading.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-13 (UTC).
- **Quote** is a sentence that exists on the page, copied with the page's markup removed. Where the page's text breaks across lines, the quote is joined into one line.
- The Hermes documentation addresses used here, `https://hermes-agent.nousresearch.com/docs/...`, redirect (HTTP 301) to `https://hermesagent.com/docs/...`. The site sits behind a bot check that answers some plain command-line downloads with a bot-check page instead of the documentation, so the quotes were checked by reading the rendered pages: with a browser (the page text was saved and every quote was searched for in it, after removing markup and collapsing whitespace) and with a page-extraction tool.
- A row proves what the source says. It does not prove the claim is true of your setup, and it does not prove this project's method works. For that, see [ADOPTION.md](ADOPTION.md) section 2.
- **Commands.** Hermes commands were read from their `--help` text, run on 2026-12-13. Commands that list, create, change or delete anything were **not run**: their listings would show the setup of whoever runs them, and the others change it. Section "Commands" says which were run.

To check a Hermes quote yourself, open the page in a browser and use the browser's find (Ctrl+F) for the quote. A quote may be split across lines or by markup (a link, bold text, a table cell), so if the whole quote is not found, search for its first few words, then for its last few words. The pages change; a failed find later means the page changed, not necessarily that the row was wrong.

Pages used: Kanban <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban>; Profiles <https://hermes-agent.nousresearch.com/docs/user-guide/profiles>; Security <https://hermes-agent.nousresearch.com/docs/user-guide/security>; Skills <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>. H-rows quote the Kanban page, P-rows the Profiles page, S-rows the Security page and K-rows the Skills page.

## Hermes pages: Kanban

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| H1 | ADOPTION 3: the board is the channel for cards | Kanban page, opening paragraph | 2026-12-13 | "Hermes Kanban is a durable task board, shared across all your Hermes agents, that lets multiple named agents collaborate on work without fragile in-process subagent swarms." |
| H2 | METHOD 2 and 8: the board is readable by every agent that uses it | Kanban page, opening paragraph | 2026-12-13 | "every handoff is a row anyone can read and write" |
| H3 | skills: how a lead creates cards | Kanban page, section "Two surfaces" | 2026-12-13 | "Agents drive the board through a dedicated kanban_* toolset" |
| H4 | METHOD 8: Hermes's own roles are a convention | Kanban page, section "How workers interact with the board" | 2026-12-13 | "the convention (encoded in the auto-injected kanban guidance) is that worker agents don't fan out or route unrelated work, and orchestrator agents don't execute implementation work." |
| H5 | METHOD 8: workers are task-scoped | Kanban page, section "How workers interact with the board" | 2026-12-13 | "Dispatcher-spawned workers are still task-scoped for destructive lifecycle operations and cannot mutate unrelated tasks." |
| H6 | METHOD 8: what block does | Kanban page, section "How workers interact with the board" (tool table, `kanban_block`) | 2026-12-13 | "Stop work and route by why" |
| H7 | METHOD 8, OPERATIONS 3i: some blocks surface to a human | Kanban page, same table row | 2026-12-13 | "needs_input/capability/transient (surface to a human)" |
| H8 | METHOD 8, OPERATIONS 3i: unblock is an orchestrator tool | Kanban page, same table (`kanban_unblock`) | 2026-12-13 | "(Orchestrators) restore a blocked task to its source phase (review or ready), or todo while a parent remains open." |
| H9 | the human can step in on a card | Kanban page, section "Kanban vs. delegate_task" (table row "Human in the loop") | 2026-12-13 | "Comment / unblock at any point" |
| H10 | when a board suits | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | "Use Kanban when work crosses agent boundaries, needs to survive restarts, might need human input, might be picked up by a different role, or needs to be discoverable after the fact." |
| H11 | OPERATIONS 3e: who is subscribed by default | Kanban page, section "Kanban vs. delegate_task" (table row "Parent") | 2026-12-13 | "A gateway, TUI or Desktop chat that creates a task is subscribed to its completion and block events by default; a classic CLI, cron or scripted create is not" |
| H12 | OPERATIONS 3e: what a subscription delivers | Kanban page, section "Gateway notifications" | 2026-12-13 | "The gateway's background notifier polls task_events every few seconds and delivers one message per terminal event (completed, blocked, gave_up, crashed, timed_out) to that chat." |
| H13 | METHOD 8: a woken turn is unattended | Kanban page, section "Delivery modes" | 2026-12-13 | "Nobody typed a wake turn, so it runs unattended: a command that would ask for approval resolves from approvals.unattended_mode (default deny) instead of posting an approval card to the chat" |
| H14 | OPERATIONS 3c: the board toolset is enabled per profile | Kanban page, section "Enabling tools for a chat agent" | 2026-12-13 | "The Desktop Kanban plugin displays the board; it does not grant the chat agent permission to manage tasks." |
| H15 | ADOPTION 9, OPERATIONS 3a: a dedicated board | Kanban page, section "Boards (multi-project)" | 2026-12-13 | "Boards let you separate unrelated streams of work — one per project, repo, or domain — into isolated queues." |
| H16 | ADOPTION 9, OPERATIONS 3a: workers see only their board | Kanban page, section "Boards (multi-project)" | 2026-12-13 | "Workers spawned for a task see only their board's tasks" |
| H17 | ADOPTION 3, OPERATIONS 1: the dispatcher needs a gateway | Kanban page, section "Gateway-embedded dispatcher (default)" | 2026-12-13 | "if the gateway is up, ready tasks get picked up on the next tick (60s by default)." |
| H18 | METHOD 7: keep secrets out of hand-offs | Kanban page, section "Recommended handoff evidence" | 2026-12-13 | "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." |
| H19 | METHOD 7: hand-off fields are a convention | Kanban page, section "Recommended handoff evidence" | 2026-12-13 | "These keys are a convention, not a schema requirement." |
| H20 | ADOPTION 3: one machine | Kanban page, section "Out of scope" | 2026-12-13 | "Kanban is deliberately single-host." |
| H21 | METHOD 4: a fix is a new record | Kanban page, section "Handing context to follow-up cards" | 2026-12-13 | "Completed cards are immutable history — their context flows forward through the parent link." |
| H22 | INSTALL, OPERATIONS: a scratch workspace is deleted | Kanban page, section "Core concepts" (Workspace) | 2026-12-13 | "Deleted when the task completes — scratch is ephemeral by design." |
| H24 | OPERATIONS 3c: the command for the board toolset | Kanban page, section "Enabling tools for a chat agent" (the command line shown) | 2026-12-13 | "hermes -p planner tools enable kanban" |
| H25 | OPERATIONS 3e: subscriptions clean up | Kanban page, section "Gateway notifications" | 2026-12-13 | "A subscription removes itself automatically once the task reaches done or archived; no cleanup needed." |
| H26 | OPERATIONS 3d: starting the gateway | Kanban page, section "Quick start" (the comment above the command `hermes gateway start`) | 2026-12-13 | "Start the gateway (hosts the embedded dispatcher)" |

(There is no H23; the ids were not renumbered.)

## Hermes pages: Profiles

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| P1 | METHOD 8, ADOPTION 4: a profile has its own home, config and skills | Profiles page, section "What are agents?" | 2026-12-13 | "An agent is a separate Hermes home directory. Each agent gets its own directory containing its own config.yaml, .env, SOUL.md, memories, sessions, skills, cron jobs, and state database." |
| P2 | METHOD 6, OPERATIONS 3f: each profile has its own environment file | Profiles page, section "Running gateways" | 2026-12-13 | "Each agent has its own .env file." |
| P3 | METHOD 8, ADOPTION 9: not a sandbox | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | "A sandbox is what limits filesystem access. Agents are not sandboxes." |
| P4 | METHOD 6 and 8, OPERATIONS 3f: same filesystem access | Profiles page, same section | 2026-12-13 | "On the default local terminal backend, the agent still has the same filesystem access as your user account. A separate agent does not stop it from accessing folders outside its own directory." |
| P5 | METHOD 8: what HERMES_HOME bounds | Profiles page, section "How it works" | 2026-12-13 | "HERMES_HOME is the agent boundary. It controls Hermes config, .env, memory, sessions, skills, logs, cron jobs, gateway state, and other Hermes data." |
| P6 | METHOD 8: shared user-level CLI state | Profiles page, section "How it works" | 2026-12-13 | "The tradeoff is that host agents share normal user-level CLI state by default." |
| P7 | OPERATIONS 3b: describe each profile | Profiles page, section "Creating an agent" | 2026-12-13 | "so the orchestrator knows what it's good at" |
| P8 | ADOPTION 9, OPERATIONS 3b: a blank profile gets the current profile's keys | Profiles page, section "Creating an agent" (Blank agent) | 2026-12-13 | "It gets the current agent's API keys (bot tokens and allowlists left out) and model" |
| P9 | ADOPTION 9, OPERATIONS 3b: what --clone copies | Profiles page, section "Clone config only" | 2026-12-13 | "Copies your current agent's config.yaml, .env, SOUL.md, skills, and the curated memory files" |
| P10 | METHOD 8, OPERATIONS 3b: an instruction file guides, it does not enforce | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | "SOUL.md can guide the model, but it does not enforce a workspace boundary." |
| P11 | OPERATIONS 8: deleting a profile | Profiles page, section "Deleting an agent" | 2026-12-13 | "This stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data." |
| P12 | OPERATIONS: `-p` targets a profile | Profiles page, section "Command aliases" | 2026-12-13 | "The alias works with every hermes subcommand — it's just hermes -p <name> under the hood." |
| P13 | README: agent and profile are the same thing | Profiles page, section "Agents, running agents, and bots" | 2026-12-13 | "Agents were called profiles before, which is why the CLI manages them with hermes profile." |
| P14 | ADOPTION 11: the documentation names a flag the installed `--help` does not list | Profiles page, section "Creating an agent" | 2026-12-13 | "--no-credentials copies no keys, logins or model; run mybot setup afterwards." |

## Hermes pages: Security

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| S1 | METHOD 8: dangerous-command approval | Security page, section "Dangerous Command Approval" | 2026-12-13 | "Before executing any command, Hermes checks it against a curated list of dangerous patterns. If a match is found, the user must explicitly approve it." |
| S2 | METHOD 8: an unanswered prompt is a denial | Security page, section "Approval Timeout" | 2026-12-13 | "If no response is given within the timeout, the command is denied by default (fail-closed)." |
| S3 | METHOD 8: approvals can be switched off | Security page, section "Approval Modes" | 2026-12-13 | "Setting approvals.mode: off disables all safety prompts." |
| S4 | METHOD 8: YOLO mode | Security page, section "YOLO Mode" | 2026-12-13 | "YOLO mode bypasses all dangerous command approval prompts for the current session." |
| S5 | METHOD 8: container backends skip the check | Security page, section "What Triggers Approval" (note "Container bypass") | 2026-12-13 | "dangerous command checks are skipped because the container itself is the security boundary." |
| S6 | METHOD 8: a one-shot session denies instead of asking | Security page, section "Approval Modes" (table, `single_query_mode`) | 2026-12-13 | "A -q session runs a single turn and exits with no user waiting to answer prompts; deny blocks the command (the agent must find another path)" |
| S7 | METHOD 8: deny rules are a shell-command policy | Security page, section "User-Defined Deny Rules" (Threat model) | 2026-12-13 | "Deny rules are a shell-command policy, not a complete shell interpreter or an OS capability sandbox." |
| S8 | METHOD 8, ADOPTION 10: containment | Security page, same Threat model note | 2026-12-13 | "For containment, use OS permissions and an isolated backend with appropriately restricted mounts, credentials, and network access." |
| S9 | METHOD 6 and 8, OPERATIONS 3f: the terminal reaches what the user can reach | Security page, section "File Write Safety" (Defense-in-depth note) | 2026-12-13 | "The terminal tool runs as the same OS user and can still cat or overwrite denied paths via shell commands." |
| S10 | METHOD 8: container lifecycle is on the approval list | Security page, section "What Triggers Approval" (table, `docker stop/kill/restart` row) | 2026-12-13 | "Container lifecycle (also catches global flags and docker-compose)" |
| S11 | METHOD 8: service stops are on the approval list | Security page, same table (`systemctl` row) | 2026-12-13 | "Stop/restart/disable system services" |
| S12 | METHOD 8: an "always" answer is remembered | Security page, section "Permanent Allowlist" | 2026-12-13 | "These patterns are loaded at startup and silently approved in all future sessions." |
| S13 | OPERATIONS 3f: sensitive variables are stripped from child processes | Security page, section "Environment Variable Passthrough" | 2026-12-13 | "Both execute_code and terminal strip sensitive environment variables from child processes to prevent credential exfiltration by LLM-generated code." |
| S14 | OPERATIONS 3f: the passthrough setting | Security page, section "Environment Variable Passthrough" (How It Works) | 2026-12-13 | "For env vars not declared by any skill, add them to terminal.env_passthrough in config.yaml:" |
| S15 | OPERATIONS 3f: protect the environment file | Security page, section "Gateway Deployment Checklist" | 2026-12-13 | "Store secrets securely — keep API keys in ~/.hermes/.env with proper file permissions" |
| S16 | METHOD 4: what Hermes scans for prompt injection | Security page, section "Context File Injection Protection" | 2026-12-13 | "Context files (AGENTS.md, .cursorrules, SOUL.md) are scanned for prompt injection before being included in the system prompt." |
| S17 | METHOD 8: a floor under approval mode | Security page, section "Hardline Blocklist (Always-On Floor)" | 2026-12-13 | "Some commands are so catastrophic — irreversible filesystem wipes, fork bombs, direct block-device writes — that Hermes refuses to run them regardless of:" |
| S18 | ADOPTION 10: user-editable deny rules | Security page, section "User-Defined Deny Rules" | 2026-12-13 | "approvals.deny is its user-editable counterpart: a list of glob patterns that block matching terminal commands unconditionally" |

## Hermes pages: Skills

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| K1 | INSTALL, ADOPTION 9: where Hermes skills live | Skills page, opening section | 2026-12-13 | "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." |
| K2 | METHOD 8: a skill cannot enforce | Skills page, opening section | 2026-12-13 | "The agent can modify or delete any skill." |
| K3 | README: skills load on demand | Skills page, section "Progressive Disclosure" | 2026-12-13 | "The agent only loads the full skill content when it actually needs it." |

## Other tools' install locations (TARGETS)

Only the install locations of other tools, read to say where the installer's files go. None of these pages describes this project.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| T1 | TARGETS, Claude Code: personal skills | <https://code.claude.com/docs/en/skills>, section on creating a skill | 2026-12-13 | "Personal skills are available across all your projects." |
| T2 | TARGETS, Codex: the home instruction file | <https://learn.chatgpt.com/docs/agent-configuration/agents-md>, section "Global scope" | 2026-12-13 | "In your Codex home directory (defaults to ~/.codex, unless you set CODEX_HOME), Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." |
| T3 | TARGETS, OpenCode: the global instruction file | <https://opencode.ai/docs/instructions/>, section on placing AGENTS.md | 2026-12-13 | "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." |

## Paraphrase rows and this project's own readings

These rows rest on something that could not be quoted as one sentence, or on a reading of what a page does not say. They are marked so.

| ID | Used for | Source | Accessed | What the page says (paraphrase) or what this project read |
|----|----------|--------|----------|-----------------------------------------------------------|
| PP1 | METHOD 8: the approval list is made of shell patterns | Security page, section "What Triggers Approval" | 2026-12-13 | **Paraphrase and a reading of absence.** The table of patterns lists shell shapes: recursive deletes, world-writable permissions, formatting, service stops and restarts, container lifecycle and destruction, piping remote content into a shell, and others. None of the rows names a call to a firewall, hypervisor, storage or home automation API. This project reads that as "do not assume a prompt appears for such a call"; the page does not say it. |
| PP2 | ADOPTION 11: the docs name flags the installed help does not list | Profiles page, section "Creating an agent" against `hermes profile create --help` (C3) | 2026-12-13 | **Paraphrase.** The page names `--isolated-auth` and `--no-credentials`; the `--help` text of v0.22.6 lists neither. This page therefore uses only flags the `--help` text shows. |
| PP3 | METHOD 8: what a card-started worker does at a dangerous-command prompt | Kanban page "Delivery modes" and Security page "Remote repository writes with nobody present" | 2026-12-13 | **Not established.** The Security page says that "every Kanban worker" is treated as a request that is not the user's own, and that under `single_query_mode: deny` it refuses a listed set of remote writes. No single sentence states what a dispatcher-spawned worker does for every dangerous command. This project makes no claim about it; test it before relying on it. |
| PP4 | METHOD 8: who may unblock | Kanban page, tool table | 2026-12-13 | **This project's reading.** The table marks `kanban_unblock` as an orchestrator tool and says nothing that restricts it to a person. Whether a given profile holds it depends on its toolset. |

## Commands

Every statement this project makes about a Hermes command rests on the `--help` text below, read on 2026-12-13 from Hermes Agent v0.22.6 (the first line of `hermes --version` begins `Hermes Agent v0.22.6`). The lines are copied from the real output; where the first line is a usage line that lists every subcommand, only the description lines are reproduced. **Only `--help` was run.** No command that lists, creates, changes or deletes anything was run, because each would show or change the setup of the person running it.

### C1. `hermes --version`

Used for: the version this project was checked against.

```text
Hermes Agent v0.22.6
```

(The first words of the first line. The rest of the line is a build identifier and is not reproduced.)

### C2. `hermes profile --help`

Used for: that profiles are managed with this command; `list`, `use`, `create`, `delete`, `describe`.

```text
    list                List all profiles
    use                 Set sticky default profile
    create              Create a new profile
    delete              Delete a profile
    describe            Read or set a profile's description (used by the
                        kanban orchestrator)
```

### C3. `hermes profile create --help`

Used for: `--description`, `--clone`, `--no-skills`, and which flags exist.

```text
usage: hermes profile create [-h] [--clone] [--clone-all]
                             [--clone-from SOURCE] [--clone-channels]
                             [--sync-imports] [--no-alias] [--no-skills]
                             [--description DESCRIPTION]
                             profile_name
```

and the option lines:

```text
  --clone               Copy config.yaml, .env, SOUL.md, and skills from
                        active profile (messaging bot tokens/allowlists are
  --no-skills           Create an empty profile with no bundled skills (opts
  --description DESCRIPTION
                        One- or two-sentence description of what this profile
                        is good at. Used by the kanban decomposer to route
```

### C4. `hermes profile list --help`

Used for: the read-only listing in the decision table.

```text
usage: hermes profile list [-h]
```

### C5. `hermes kanban --help`

Used for: what the board is; the verbs; the `--board` option; `block`, `unblock`, `notify-subscribe`.

```text
usage: hermes kanban [-h] [--board <slug>]
```

```text
Durable SQLite-backed task board shared across Hermes profiles. Tasks are
claimed atomically, can depend on other tasks, and are executed by a named
profile in an isolated workspace.
```

and from the list of verbs:

```text
    create              Create a new task
    list (ls)           List tasks
    show                Show a task with comments + events
    block               Mark one or more tasks blocked
    unblock             Return blocked/scheduled tasks to ready, or todo while
                        parents remain open
    stats               Per-status + per-assignee counts + oldest-ready age
    notify-subscribe    Subscribe a gateway source to a task's terminal events
    assignees           List known profiles + per-profile task counts (union
                        of ~/.hermes/profiles/ and current assignees on the
                        board)
```

### C6. `hermes kanban boards --help`

Used for: boards as isolated queues; the verbs `create`, `list`, `rm`, `show`.

```text
Boards let you separate unrelated streams of work (projects, repos, domains)
into isolated queues. Each board has its own DB, workspaces directory, and
dispatcher loop — tasks on one board cannot collide with tasks on another. The
first board is 'default' and always exists.
```

### C7. `hermes kanban boards create --help`

Used for: the slug, `--name`, `--switch`.

```text
usage: hermes kanban boards create [-h] [--name NAME]
                                   [--description DESCRIPTION] [--icon ICON]
                                   [--color COLOR] [--switch]
                                   [--default-workdir DEFAULT_WORKDIR]
                                   slug
```

```text
  --switch              Switch to the new board after creating it
```

### C8. `hermes kanban boards list --help`

Used for: the read-only listing of boards.

```text
usage: hermes kanban boards list [-h] [--json] [--all]
```

### C9. `hermes kanban boards rm --help`

Used for: undoing a board.

```text
  --delete    Hard-delete the board directory instead of archiving it. Default
              is to move it to boards/_archived/ so it's recoverable.
```

### C10. `hermes kanban create --help`

Used for: creating a card.

```text
usage: hermes kanban create [-h] [--body BODY] [--body-file PATH]
                            [--assignee ASSIGNEE] [--parent PARENT]
```

```text
  --body-file PATH      Read the opening post from a file ('-' = stdin), so
  --assignee ASSIGNEE   Profile name to assign
  --parent PARENT       Parent task id (repeatable)
  --workspace WORKSPACE
                        scratch | worktree | worktree:<path> | dir:<path>
```

### C11. `hermes kanban list --help`

Used for: the read-only listing of cards.

```text
usage: hermes kanban list [-h] [--mine] [--assignee ASSIGNEE]
                          [--status {archived,blocked,done,ready,review,running,scheduled,todo,triage}]
```

```text
  --json
```

### C12. `hermes kanban show --help`

Used for: reading one card.

```text
usage: hermes kanban show [-h] [--json] [--state-type {status,outcome}]
                          [--state-name VALUE]
                          task_id
```

### C13. `hermes kanban stats --help` and `hermes kanban assignees --help`

Used for: the read-only counts.

```text
usage: hermes kanban stats [-h] [--json]
usage: hermes kanban assignees [-h] [--json]
```

### C14. `hermes kanban block --help`, `unblock --help`, `comment --help`

Used for: how a card stops and how it goes on.

```text
usage: hermes kanban block [-h] [--ids IDS [IDS ...]]
                           [--kind {capability,dependency,needs_input,transient}]
                           task_id [reason ...]
```

```text
  --kind {capability,dependency,needs_input,transient}
                        Typed block reason. 'dependency' waits in todo (auto-
                        promoted when parents finish, no human);
                        'needs_input'/'capability' go to blocked for a human;
```

```text
usage: hermes kanban unblock [-h] [--reason REASON] task_ids [task_ids ...]
usage: hermes kanban comment [-h] [--author AUTHOR] [--max-len MAX_LEN]
                             task_id text [text ...]
```

### C15. `hermes kanban notify-subscribe --help`

Used for: subscribing a chat to a card.

```text
usage: hermes kanban notify-subscribe [-h] --platform PLATFORM
                                      --chat-id CHAT_ID
                                      [--thread-id THREAD_ID]
```

and, below the options:

```text
  --delivery-mode {notify,notify+wake,wake}
                        How the kanban-notifier reacts to terminal events for
                        this subscription: 'notify' (passive message only;
                        default), 'notify+wake' (message AND wake the
```

(There is no C16; the ids were not renumbered.)

### C17. `hermes gateway status --help` and `hermes gateway start --help`

Used for: whether a gateway runs; starting it.

```text
usage: hermes gateway status [-h] [--deep] [-l] [--system]
usage: hermes gateway start [-h] [--system] [--all] [--force]
```

```text
  --force     Start a separate gateway for this profile even when the default
              multiplexer already serves it (not recommended: two pollers on
              one bot token, port conflicts)
```

### C18. `hermes tools --help`, `tools list --help`, `tools enable --help`

Used for: enabling the board toolset for the lead; listing a profile's tools.

```text
usage: hermes tools [-h] [--summary] {list,disable,enable,post-setup} ...
```

```text
    list                Show all tools and their enabled/disabled status
    enable              Enable toolsets or MCP tools
```

```text
usage: hermes tools enable [-h] [--platform PLATFORM] NAME [NAME ...]
```

### C19. `hermes skills list --help`

Used for: listing installed skills, per profile.

```text
usage: hermes skills list [-h] [--source {all,hub,builtin,local}]
                          [--enabled-only]
```

```text
  --enabled-only        Hide disabled skills. Use with -p <profile> to see
                        exactly which skills will load for that profile.
```

### C20. `hermes config get --help`

Used for: reading one setting.

```text
usage: hermes config get [-h] [--json] [--raw] [key]
```

and, from `hermes config --help`, the line that says what `show` does (the page tells readers not to use it):

```text
    show                Show current configuration
```

```text
  --raw       Print credential values unmasked (default masks
              api_key/token/secret-shaped values)
```

### C21. `hermes --help`

Used for: the `-p` option.

```text
    hermes -p <profile> <cmd>     Run any command against a named profile's
                                  home (also --profile) — e.g. hermes -p coder gateway stop
```

### C22. This project's own tools

Not Hermes commands. `python3 -I -B tools/it-team/plancheck.py --help` and `python3 -I -B install.py --help` print their own usage; [OPERATIONS.md](OPERATIONS.md) and [INSTALL.md](INSTALL.md) quote real runs of both.

### R. Read-only commands: which were run

| Command | Run? |
|---------|------|
| `hermes --version` | Yes: first words in C1 |
| every other command in the decision table (`hermes profile list`, `hermes kanban boards list`, `hermes kanban assignees`, `hermes kanban stats`, `hermes kanban list --status done`, `hermes kanban show <card-id>`, `hermes gateway status`, `hermes skills list`, `hermes -p <profile> tools list`, `hermes config get approvals.mode`) | **No.** They only read, but they print the setup of the person who runs them; only their `--help` text was read |

### Not run, and why

- The commands that create, change or delete: `hermes profile create`, `hermes profile delete`, `hermes kanban boards create`, `hermes kanban boards rm`, `hermes kanban create`, `hermes kanban block`, `hermes kanban unblock`, `hermes kanban comment`, `hermes kanban notify-subscribe`, `hermes tools enable`, `hermes gateway start`. Their flags come from `--help` only. No card, board, profile, subscription or setting was created or changed while writing this page.
- `hermes config get approvals.mode`: the key name comes from the Security page's configuration example (`approvals:` then `mode:`), not from running the command. If the key is not set in your configuration, the command may print nothing or an error: write "not set".
- `hermes -p <profile> ...`: used with commands above; `-p` was read from C21 and from the Profiles page (P12).
- The behaviour of a profile's environment variable inside an operator's terminal commands (OPERATIONS 3f), the copying of a skill folder into a named profile's skills folder, and what a dispatcher-spawned worker does at a dangerous-command prompt (PP3): all untested.

## Vendor documentation rows

Rows for each product's vendor documentation (Proxmox, OPNsense, AdGuard Home, Nginx Proxy Manager, Twingate, TrueNAS, Docker, Home Assistant, Ubuntu) are added with its product skill. The same rules apply to them: a vendor URL, the access date, and a quote that exists on that page, or a marked paraphrase.

**Proxmox VE, OPNsense, AdGuard Home and Nginx Proxy Manager (skills `it-proxmox`, `it-opnsense` and `it-dns-and-proxy`).** The rows below are for these four products; rows for the other products come with their skills.

How these rows were made and how to check them:

- Each page was read on 2026-12-13 as saved text (the page's HTML with tags removed, entities decoded and whitespace collapsed), and each quote was searched for in that text. Several pages were also read with a page-extraction tool as a cross-check; it showed two differences: it dropped a menu path on one OPNsense page (see the OPNsense note), and it prints option names beside their types without the spacing of the saved text (see the third point below).
- A quote keeps the page's own spelling and typographic quotation marks. Where a page's text sits in a code block, a note box or a table, the quote is joined into one line. Where a row sits in a table of the page, the "Used for" cell says so.
- A quote about a command option (for example `vzdump --storage`) is the sentence the page pairs with the option, because the way a page prints an option name next to its type differs between extraction tools. The option's name is in the "Used for" cell.
- The ids are labels, not a count: VP, VO, VD and VN are the four products. The rows are not in order of use.
- What the pages establish is what their authors wrote. No command in the three skills was run against any product, and none of these rows proves that a command works on your version.

What the pages say about their version: the Proxmox VE pages print "version 9.3.1" (row VP1); the OPNsense pages print none (the Releases page lists 26.7 as the newest series, row VO1); the AdGuard Home pages print none (the repository changelog's newest entry is v1.0.2, row VD1); the Nginx Proxy Manager pages print none except the image tag `2.17.1` in their examples (row VN1).

Statements in the three skills that are this project's own reading or inference, not quoted from a page (each is marked "inference" or "reading" in the skill):

- That a root shell on a Proxmox VE node holds more rights than a read-only token (it follows from rows VP18 and VP51 and from how a token is limited, VP3).
- That a Proxmox VE snapshot does not survive the loss of its guest or storage (it follows from VP39).
- That passing `--remove 0` to `vzdump` keeps an earlier backup from being pruned (it follows from VP34).
- That OPNsense has no read-only privilege (an absence, row VO39), and that no OPNsense API call lists a key's privileges (not found in the pages read).
- That AdGuard Home has one access level only (it follows from VD3), and that it has no export or backup command (an absence in the pages read).
- That a copy of the Nginx Proxy Manager data and `letsencrypt` folders plus a dump of an external database is a restore point, and that it should be taken with the container stopped (the pages show where state lives, rows VN12 to VN15, and say nothing about backup).
- That a bad custom Nginx snippet can stop every proxy host (rated as a risk by the round-up rule, not stated by the pages).
- The tier examples, which are this method's classification of each change, not a vendor statement.

### Proxmox VE (rows VP)

Pages: Administration Guide <https://pve.proxmox.com/pve-docs/pve-admin-guide.html> (prints "version 9.3.1"); pveum(1) <https://pve.proxmox.com/pve-docs/pveum.1.html>, vzdump(1) <https://pve.proxmox.com/pve-docs/vzdump.1.html> and pvesh(1) <https://pve.proxmox.com/pve-docs/pvesh.1.html> (each prints the same "version 9.3.1" line); the API wiki page <https://pve.proxmox.com/wiki/Proxmox_VE_API> (a wiki page: it prints no product version; its footer says it was last edited on 4 February 2026). Options are named in the "Used for" column where the option list pairs a name with a sentence; the quote is the sentence.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VP1 | it-proxmox, last-checked line: the version the documentation describes | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, front matter | 2026-12-13 | "version 9.3.1, Wed Nov 25 12:29:50 CET 2026" |
| VP2 | it-proxmox, Access: the credential type | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "API tokens allow stateless access to most parts of the REST API from another system, software, or API client." |
| VP3 | it-proxmox, Access: effective permissions of a token | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "Separated privileges: The token needs to be given explicit access with ACLs. Its effective permissions are calculated by intersecting user and token permissions. This is the default for newly created tokens." |
| VP4 | it-proxmox, Access: a token never has more than its user | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Limited API Token for Monitoring" | 2026-12-13 | "Permissions on API tokens are always a subset of those of their corresponding user, meaning that an API token can’t be used to carry out a task that the backing user has no permission to do." |
| VP5 | it-proxmox, Access: the value is shown once | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "The token value is only displayed/returned once when the token is generated. It cannot be retrieved again over the API at a later time!" |
| VP6 | it-proxmox, Access: the Authorization header | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "To use an API token, set the HTTP header Authorization to the displayed value of the form PVEAPIToken=USER@REALM!TOKENID=UUID when making API requests, or refer to your API client’s documentation." |
| VP7 | it-proxmox, Access and Pitfalls: console endpoints refuse tokens | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "Exceptions are endpoints that provide access to the virtual machine or system console. These endpoints require user privileges and cannot be accessed via an API token." |
| VP8 | it-proxmox, Access: the read-only role | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Roles and Privileges" | 2026-12-13 | "PVEAuditor: has read only access" |
| VP9 | it-proxmox, Access: the commands that make a read-only token | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Limited API Token for Monitoring" | 2026-12-13 | "Add a new API token with separate privileges, which is only allowed to view VM information (for example, for monitoring purposes): pveum user token add joe@pve monitoring -privsep 1 pveum acl modify /vms -token 'joe@pve!monitoring' -role PVEAuditor" |
| VP10 | it-proxmox, Access and Plan checklist: check a token's effective permissions | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Limited API Token for Monitoring" | 2026-12-13 | "Verify the permissions of the user and token: pveum user permissions joe@pve pveum user token permissions joe@pve monitoring" |
| VP11 | it-proxmox, Access: what the token-permissions command returns | <https://pve.proxmox.com/pve-docs/pveum.1.html>, command list (`pveum user token permissions`) | 2026-12-13 | "Retrieve effective permissions of given token." |
| VP12 | it-proxmox, Access and Pitfalls: set an expiry | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "API Tokens" | 2026-12-13 | "Set an expire timestamp (Unix epoch seconds) when creating a token so that abandoned automation does not silently keep working. The authentication code refuses requests once the deadline has passed." |
| VP13 | it-proxmox, Access: privileges a backup needs | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Privileges" | 2026-12-13 | "VM.Backup: backup/restore VMs" |
| VP14 | it-proxmox, Access: privileges a backup needs | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Privileges" | 2026-12-13 | "Datastore.AllocateSpace: allocate space on a datastore" |
| VP15 | it-proxmox, Observe: the HTTPS API base URL | <https://pve.proxmox.com/wiki/Proxmox_VE_API>, section "API URL" | 2026-12-13 | "The API uses the HTTPS protocol and the server listens to port 8006. So the base URL for that API is https://your.server:8006/api2/json/" |
| VP16 | it-proxmox, Access and Pitfalls: keep the header out of the command line | <https://pve.proxmox.com/wiki/Proxmox_VE_API>, section "Authentication" | 2026-12-13 | "We recommend placing the entire header in a file accessible only by your user." |
| VP17 | it-proxmox, Observe: a node-status read over HTTPS (the path `/nodes/<node>/status`) | <https://pve.proxmox.com/wiki/Proxmox_VE_API>, section "Test auth credentials" | 2026-12-13 | "https://$APINODE:8006/api2/json/nodes/$TARGETNODE/status" |
| VP18 | it-proxmox, Observe and Pitfalls: `pvesh` calls the API without the HTTPS server | <https://pve.proxmox.com/pve-docs/pvesh.1.html>, section "DESCRIPTION" | 2026-12-13 | "The Proxmox VE management tool (pvesh) allows to directly invoke API function, without using the REST/HTTPS server." |
| VP19 | it-proxmox, Observe: `pvesh get /version` | <https://pve.proxmox.com/wiki/Proxmox_VE_API>, section "pvesh" examples | 2026-12-13 | "get current version pvesh get /version" |
| VP20 | it-proxmox, Observe: `pvesh get /nodes` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "pvesh" EXAMPLES | 2026-12-13 | "Get the list of nodes in my cluster # pvesh get /nodes" |
| VP21 | it-proxmox, Observe: `pvesh get /cluster/resources` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Guest Identity", "Reading the Identity" | 2026-12-13 | "# pvesh get /cluster/resources --type vm --output-format json-pretty" |
| VP22 | it-proxmox, Observe: `qm list` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `qm` | 2026-12-13 | "qm list [OPTIONS] Virtual machine index (per node)." |
| VP23 | it-proxmox, Observe: `pct list` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `pct` | 2026-12-13 | "pct list LXC container index (per node)." |
| VP24 | it-proxmox, Observe: `qm config`, `pct config` and the API paths of a guest's configuration | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Guest Identity", "Reading the Identity" | 2026-12-13 | "The guest configuration, for example with qm config <vmid> or pct config <vmid>, and through the API paths /nodes/<node>/qemu/<vmid>/config and /nodes/<node>/lxc/<vmid>/config." |
| VP25 | it-proxmox, Observe and Verify: `qm status` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `qm` | 2026-12-13 | "qm status <vmid> [OPTIONS] Show VM status." |
| VP26 | it-proxmox, Observe: `pvesm status` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Storage", command summary | 2026-12-13 | "List storage status pvesm status" |
| VP27 | it-proxmox, Observe and Restore points: `pvesm list` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Storage", command summary | 2026-12-13 | "List storage contents pvesm list <STORAGE_ID> [--vmid <VMID>]" |
| VP28 | it-proxmox, Observe: `pvecm status` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `pvecm` | 2026-12-13 | "pvecm status Displays the local view of the cluster status." |
| VP29 | it-proxmox, Observe: `pve-firewall status` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Services and Commands" | 2026-12-13 | "To get the status use: # pve-firewall status The above command reads and compiles all firewall rules, so you will see warnings if your firewall configuration contains any errors." |
| VP30 | it-proxmox, Restore points: a backup is full and holds the configuration | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, chapter "Backup and Restore" | 2026-12-13 | "Proxmox VE backups are always full backups - containing the VM/CT configuration and all data." |
| VP31 | it-proxmox, Restore points: snapshot mode | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Backup Modes" | 2026-12-13 | "This mode provides the lowest operation downtime, at the cost of a small inconsistency risk." |
| VP32 | it-proxmox, Restore points: the form of the `vzdump` command and `--mode snapshot` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Examples" (of Backup and Restore) | 2026-12-13 | "Use snapshot mode (no downtime) and non-default dump directory. # vzdump 777 --dumpdir /mnt/backup --mode snapshot" |
| VP33 | it-proxmox, Restore points: option `--storage` | <https://pve.proxmox.com/pve-docs/vzdump.1.html>, option list | 2026-12-13 | "Store resulting file to this storage." |
| VP34 | it-proxmox, Restore points and Pitfalls: option `--remove` (default 1) | <https://pve.proxmox.com/pve-docs/vzdump.1.html>, option list | 2026-12-13 | "Prune older backups according to prune-backups." |
| VP35 | it-proxmox, Restore points: option `--protected` | <https://pve.proxmox.com/pve-docs/vzdump.1.html>, option list | 2026-12-13 | "If true, mark backup(s) as protected." |
| VP36 | it-proxmox, Restore points: what protection does not stop | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Backup Protection" | 2026-12-13 | "However, this is enforced by Proxmox VE and not the file-system, that means that a manual removal of a backup file itself is still possible for anyone with write access to the underlying backup storage." |
| VP37 | it-proxmox, Restore points: not backed up (mounts) | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Backup Modes" | 2026-12-13 | "Device and bind mounts are never backed up as their content is managed outside the Proxmox VE storage library." |
| VP38 | it-proxmox, Restore points: not backed up (extra mount points) | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Backup Modes" | 2026-12-13 | "By default additional mount points besides the Root Disk mount point are not included in backups." |
| VP39 | it-proxmox, Restore points: where a snapshot is recorded | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Snapshots" (of `qm`) | 2026-12-13 | "When you create a snapshot, qm stores the configuration at snapshot time into a separate snapshot section within the same configuration file." |
| VP40 | it-proxmox, Restore points: `qm snapshot` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `qm` | 2026-12-13 | "qm snapshot <vmid> <snapname> [OPTIONS] Snapshot a VM." |
| VP41 | it-proxmox, Restore points: `pct snapshot` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, manual page `pct` | 2026-12-13 | "pct snapshot <vmid> <snapname> [OPTIONS] Snapshot a container." |
| VP42 | it-proxmox, Restore points: the host's configuration database | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Recovery" (of the cluster file system) | 2026-12-13 | "it could be helpful to copy the pmxcfs database file /var/lib/pve-cluster/config.db, and move it to a new Proxmox VE host." |
| VP43 | it-proxmox, Restore points and T3: the restore tools | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Restore" | 2026-12-13 | "A backup archive can be restored through the Proxmox VE web GUI or through the following CLI tools: pct restore Container restore utility qmrestore Virtual Machine restore utility" |
| VP44 | it-proxmox, T3: a restore over an existing guest overwrites it | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Restore Over an Existing Guest" | 2026-12-13 | "Proxmox VE refuses such a restore before it overwrites the guest:" |
| VP45 | it-proxmox, T3 runbook: the form of `qmrestore` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Examples" (of Backup and Restore) | 2026-12-13 | "Restore a QemuServer VM to VM 601 # qmrestore /mnt/backup/vzdump-qemu-888.vma 601" |
| VP46 | it-proxmox, T3 runbook: the form of `pct restore` | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Examples" (of Backup and Restore) | 2026-12-13 | "Restore a container to a new CT 600 # pct restore 600 /mnt/backup/vzdump-lxc-777.tar" |
| VP47 | it-proxmox, T3 and Pitfalls: a wrong network configuration | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Apply Network Changes" | 2026-12-13 | "This also allows to ensure your changes are correct before applying, as a wrong network configuration may render a node inaccessible." |
| VP48 | it-proxmox, T3: the datacenter firewall is off by default | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Enabling the Firewall" | 2026-12-13 | "The firewall is completely disabled by default, so you need to set the enable option here:" |
| VP49 | it-proxmox, T3 and Pitfalls: enabling the firewall | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Enabling the Firewall" | 2026-12-13 | "If you enable the firewall, traffic to all hosts will be blocked by default - with some exceptions for traffic coming from the local network to the WebUI, SSH and other important services." |
| VP50 | it-proxmox, Pitfalls and Plan checklist: configuration reaches every node | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Proxmox Cluster File System (pmxcfs)" | 2026-12-13 | "Corosync replicates these files in real time to all cluster nodes." |
| VP51 | it-proxmox, Access, Observe and Pitfalls: `pvesh` is for root only (the sentence sits in a note box on the page) | <https://pve.proxmox.com/pve-docs/pvesh.1.html>, section "DESCRIPTION", note | 2026-12-13 | "Only root is allowed to do that." |
| VP52 | it-proxmox, Access and Pitfalls: the command that makes a token returns its value once | <https://pve.proxmox.com/pve-docs/pveum.1.html>, command list (`pveum user token add`) | 2026-12-13 | "Generate a new API token for a specific user. NOTE: returns API token value, which needs to be stored as it cannot be retrieved afterwards!" |
| VP53 | it-proxmox, Access: a read-only role on the root path of the permission tree | <https://pve.proxmox.com/pve-docs/pveum.1.html>, section "Auditors" | 2026-12-13 | "Example 1: Allow user joe@pve to see everything pveum acl modify / -user joe@pve -role PVEAuditor" |
| VP54 | it-proxmox, Restore points and Pitfalls: network changes are staged in a second file | <https://pve.proxmox.com/pve-docs/pve-admin-guide.html>, section "Apply Network Changes" | 2026-12-13 | "Instead, we write into a temporary file called /etc/network/interfaces.new, this way you can do many related changes at once." |

### OPNsense (rows VO)

Pages (all under <https://docs.opnsense.org/>): the documentation pages print no product version; the Releases page lists "26.7" as the newest series (row VO1), and each page carries the build mark `236efdf` in its header and the footer "Copyright 2016-2026, Deciso B.V.". The API reference pages are generated from the code and are cited for their tables; where a table row is quoted (rows VO10, VO15, VO16, VO20 and VO29), its cells are read left to right. Where a page shows a menu path such as System ‣ Configuration ‣ Backups, the quote has it as a browser shows it; the page-extraction tool used for a cross-check dropped the path on the Backups page (it printed "using the section."), so for row VO23 look for the path in a browser.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VO1 | it-opnsense, last-checked line: the newest release series the documentation lists | <https://docs.opnsense.org/releases.html>, section "Community Edition" | 2026-12-13 | "Community Edition 26.7 “Xenial Xenops” Series 26.1 “Witty Woodpecker” Series" |
| VO2 | it-opnsense, Access: the credential type | <https://docs.opnsense.org/development/how-tos/api.html>, section "Overview" | 2026-12-13 | "API access is part of the local user authentication system, but uses key/secret pairs to separate account information from machine to machine communication." |
| VO3 | it-opnsense, Access: the secret is shown once; one key per application | <https://docs.opnsense.org/development/how-tos/api.html>, section "Overview" | 2026-12-13 | "Secrets are not stored on OPNsense and can be downloaded only once, if lost, a new key has to be generated for your application. A user can have multiple keys, our advice is to create a unique key for every application in use." |
| VO4 | it-opnsense, Access: where keys are made | <https://docs.opnsense.org/manual/how-tos/user-local.html>, section "Creating and maintaining API keys" | 2026-12-13 | "Each user can have api keys for machine to machine communication, to create these use the button in the grid, which downloads a new key/secret file." |
| VO5 | it-opnsense, Access: what a key may reach is set on its owner | <https://docs.opnsense.org/development/api.html>, section "Introduction" | 2026-12-13 | "Always make sure the owner of the key is authorized to access the resource in question, the “Effective Privileges” set on the user shows which resources are accessible." |
| VO6 | it-opnsense, Access: privileges are matched to address patterns | <https://docs.opnsense.org/development/components/acl.html>, section "Overview" | 2026-12-13 | "An XML file (ACL.xml) linking logical acl keys to uri patterns" |
| VO7 | it-opnsense, Access: privileges grant access to parts of the interface | <https://docs.opnsense.org/manual/how-tos/user-local.html>, opening paragraph | 2026-12-13 | "With the local user manager in OPNsense one can add users and groups and define the privileges for granting access to certain parts of the GUI (Web Configurator)." |
| VO8 | it-opnsense, Access and Pitfalls: what the two verbs mean | <https://docs.opnsense.org/development/api.html>, section "Introduction" | 2026-12-13 | "GET Retrieves data from OPNsense POST Creates new data, updates existing data or executes an action" |
| VO9 | it-opnsense, Pitfalls: a read made with POST | <https://docs.opnsense.org/development/api.html>, section "Required parameters and expected responses" | 2026-12-13 | "pressing the reload button will execute a POST to https://opnsense.example.com/api/core/service/search containing the following raw json data:" |
| VO10 | it-opnsense, Pitfalls: the reference table lists the same call as GET | <https://docs.opnsense.org/development/api/core/core.html>, controller `ServiceController` | 2026-12-13 | "GET core service search" |
| VO11 | it-opnsense, Observe: the shape of an API address | <https://docs.opnsense.org/development/api.html>, section "Introduction" | 2026-12-13 | "https://opnsense.local/api/<module>/<controller>/<command>/[<param1>/[<param2>/...]]" |
| VO12 | it-opnsense, Observe: key and secret as basic authentication | <https://docs.opnsense.org/development/api.html>, section "Introduction" (note on Postman) | 2026-12-13 | "use the ‘basic auth’ authorization type. The $key and $secret parameters go into Username/Password respectively." |
| VO13 | it-opnsense, Observe: the firmware status address | <https://docs.opnsense.org/development/api/core/firmware.html>, "Examples" | 2026-12-13 | "https://opnsense.local/api/core/firmware/status -v" |
| VO14 | it-opnsense, Pitfalls: the sample turns off certificate checking | <https://docs.opnsense.org/development/how-tos/api.html>, section "Using cURL" | 2026-12-13 | "Simple testing with curl is also possible, the sample below uses the same credentials, but ignores the SSL certificate check (-k) for testing." |
| VO15 | it-opnsense, Pitfalls: the same page's table lists `status` as POST while its sample sends no data | <https://docs.opnsense.org/development/api/core/firmware.html>, controller table | 2026-12-13 | "POST core firmware status" |
| VO16 | it-opnsense, Observe: firmware information | <https://docs.opnsense.org/development/api/core/firmware.html>, controller table | 2026-12-13 | "GET core firmware info" |
| VO17 | it-opnsense, Pitfalls: the firewall API is not the rule pages | <https://docs.opnsense.org/development/api/core/firewall.html>, opening paragraph | 2026-12-13 | "Although the module does contains a basic user interface (in Firewall ‣ Automation), it’s mirely intended as a reference and testbed. There’s no relation to any of the rules being managed via the core system." |
| VO18 | it-opnsense, Pitfalls: what the firewall API returns | <https://docs.opnsense.org/development/api/core/firewall.html>, opening paragraph | 2026-12-13 | "Rules not visible in the web interface (Firewall ‣ Automation) will not be returned by the API either." |
| VO19 | it-opnsense, Pitfalls: the rule page says it has API support | <https://docs.opnsense.org/manual/firewall.html>, section "Firewall Rules" | 2026-12-13 | "Firewall Rules provides API support and a reworked GUI with advanced search, category folders, improved performance, and better visibility." |
| VO20 | it-opnsense, Observe: listing rules through the API | <https://docs.opnsense.org/development/api/core/firewall.html>, `FilterController` table | 2026-12-13 | "GET firewall filter search_rule" |
| VO21 | it-opnsense, Observe: the rule overview in the interface | <https://docs.opnsense.org/manual/firewall.html>, section "Firewall Rules" | 2026-12-13 | "Our overview shows all the rules that apply to the selected interface, group or floating section." |
| VO22 | it-opnsense, Pitfalls: the order and the default policy | <https://docs.opnsense.org/manual/firewall.html>, section on troubleshooting | 2026-12-13 | "remember rules are matched in order and the default (inbound) policy is block if nothing else is specified" |
| VO23 | it-opnsense, Restore points: the configuration backup | <https://docs.opnsense.org/manual/backups.html>, section "Backup" | 2026-12-13 | "You can backup and restore your machines configuration using the System ‣ Configuration ‣ Backups section." |
| VO24 | it-opnsense, Restore points: protect the backup | <https://docs.opnsense.org/manual/backups.html>, section "Backup" | 2026-12-13 | "Due to the sensitive nature of your configuration data, its advisable to protect backups with a strong password when storing them or distributing them to others." |
| VO25 | it-opnsense, Restore points: restore the complete configuration | <https://docs.opnsense.org/manual/backups.html>, section "Backup" | 2026-12-13 | "Restoring backups can either be performed partially or for the complete configuration. Since configurations usually have various components that depend on each other, it’s most safe to restore a complete configuration." |
| VO26 | it-opnsense, Restore points: console settings are not restored | <https://docs.opnsense.org/manual/backups.html>, section "Backup" (warning) | 2026-12-13 | "To avoid losing console access to the firewall in these cases, the configuration restore will not apply the backups’ console settings by default." |
| VO27 | it-opnsense, Restore points: a revert restarts nothing | <https://docs.opnsense.org/manual/backups.html>, section "History" | 2026-12-13 | "Revert to this backup (this firewall only), keep in mind no services will be restarted after this action, for a clean state a reboot might be required" |
| VO28 | it-opnsense, Restore points: older versions of the settings | <https://docs.opnsense.org/manual/backups.html>, section "History" | 2026-12-13 | "The history menu helps you track changes between modifications and offer the opportunity to download older versions of your settings." |
| VO29 | it-opnsense, Restore points: the API reference lists a backup download | <https://docs.opnsense.org/development/api/core/core.html>, controller `BackupController` | 2026-12-13 | "GET core backup download $host,$backup=null" |
| VO30 | it-opnsense, Restore points: what a snapshot is for | <https://docs.opnsense.org/manual/snapshots.html>, section "Quick Overview" | 2026-12-13 | "Snapshots capture the base system at a given moment. They’re useful for administration, as they introduce a fallback boot option when more risky operations like major upgrades or experimental configurations fail." |
| VO31 | it-opnsense, Restore points: snapshots need ZFS | <https://docs.opnsense.org/manual/snapshots.html>, section "Quick Overview" | 2026-12-13 | "Snapshots require ZFS as filesystem. UFS will not work since it does not support file system level snapshots." |
| VO32 | it-opnsense, Restore points: the documented workflow | <https://docs.opnsense.org/manual/snapshots.html>, section "Recommended Workflow" | 2026-12-13 | "Create a new Snapshot with the name known-good" |
| VO33 | it-opnsense, Restore points: rolling back needs a reboot | <https://docs.opnsense.org/manual/snapshots.html>, section "Booting a Snapshot" | 2026-12-13 | "Reboot the OPNsense to roll back to the known-good Snapshot" |
| VO34 | it-opnsense, Restore points: a virtual machine has another option | <https://docs.opnsense.org/manual/snapshots.html>, section "Tutorial" | 2026-12-13 | "A virtualized OPNsense will have other recovery options that leverage the features of the Hypervisor itself, like creating VM level snapshots." |
| VO35 | it-opnsense, Restore points and Pitfalls: when the interface is down | <https://docs.opnsense.org/manual/snapshots.html>, section "Booting a Snapshot" | 2026-12-13 | "In some cases, if the OPNsense does not boot to the WebGUI due to a software error, the Boot Menu can be used to roll back. If a Hardware Appliance does not have VGA, using the serial console is the best alternative." |
| VO36 | it-opnsense, T2: where minor updates are installed | <https://docs.opnsense.org/manual/updates.html>, section "Minor updates" | 2026-12-13 | "Updates can be installed from the web interface by going to System ‣ Firmware ‣ Status." |
| VO37 | it-opnsense, T3: a major upgrade runs offline | <https://docs.opnsense.org/manual/updates.html>, section "Major Upgrades" | 2026-12-13 | "Major updates are installed offline. This means no web or SSH server is running for you to monitor the upgrade. If something fails, you will need a secondary connection or direct access to revert to a snapshot or repair the installation." |
| VO38 | it-opnsense, T3: reset to defaults | <https://docs.opnsense.org/manual/backups.html>, section "Defaults" | 2026-12-13 | "With the defaults tool you can reset your firewall back to firmware defaults and shutdown when done." |
| VO39 | it-opnsense, Access: no read-only privilege is described (absence of a statement) | <https://docs.opnsense.org/manual/how-tos/user-local.html> and <https://docs.opnsense.org/development/components/acl.html>, read in full | 2026-12-13 | "Paraphrase (absence): the two pages describe privileges as grants to parts of the interface, matched to address patterns, and say nothing about a read-only privilege or a privilege limited to the GET verb. This is a reading of what the pages leave out, not a statement on them." |
| VO40 | it-opnsense, Pitfalls: the firewall API's rules do enter the live firewall | <https://docs.opnsense.org/development/api/core/firewall.html>, section "Concept" | 2026-12-13 | "The firewall plugin injects rules in the standard OPNsense firewall while maintaining visibility on them in the standard user interface." |
| VO41 | it-opnsense, T1, T2 and Verify: a change is staged until `apply` | <https://docs.opnsense.org/development/api/core/firewall.html>, section "Concept" | 2026-12-13 | "Changes made through the administrative endpoints are staged in the configuration; calling apply() reloads the firewall so the new ruleset becomes active." |
| VO42 | it-opnsense, T1 and T2: the address of the apply call | <https://docs.opnsense.org/development/api/core/firewall.html>, section "Administration example" (the code sample) | 2026-12-13 | "r = requests.post("%s/api/firewall/filter/apply" % remote_uri," |

### AdGuard Home (rows VD)

Pages: the Knowledge Base pages <https://adguard-dns.io/kb/adguard-home/configuration/> and <https://adguard-dns.io/kb/adguard-home/getting-started/> (they print no product version); the repository wiki pages <https://github.com/AdguardTeam/AdGuardHome/wiki/Docker> and <https://github.com/AdguardTeam/AdGuardHome/wiki/Configuration>; and two files of the official repository, the API description <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml> (read as raw text, so a quote shows its quotation marks and indentation collapsed) with its <https://github.com/AdguardTeam/AdGuardHome/blob/master/openapi/README.md>, and the changelog <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/CHANGELOG.md>, whose newest entry is the version used in the last-checked line (row VD1). The repository files are not documentation pages as such; the API description is the only vendor description of the API that was found.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VD1 | it-dns-and-proxy, last-checked line: the newest release the repository lists | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/CHANGELOG.md>, first entry | 2026-12-13 | "## [v1.0.2] - 2026-12-07" |
| VD2 | it-dns-and-proxy, Pitfalls: the page says it is unfinished | <https://adguard-dns.io/kb/adguard-home/configuration/>, top of page | 2026-12-13 | "Work on this article is still in progress. It may be reworked." |
| VD3 | it-dns-and-proxy, Access (AdGuard Home): the web user has a name and a password | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "users" | 2026-12-13 | "Web user info. If set to an empty list ([]), authentication is disabled. It has the following properties: name: User name. password: BCrypt-encrypted password." |
| VD4 | it-dns-and-proxy, Access (AdGuard Home): basic authentication | <https://github.com/AdguardTeam/AdGuardHome/blob/master/openapi/README.md>, section "Authentication" | 2026-12-13 | "If AdGuard Home’s web user is password-protected, a web client must use authentication mechanism when sending requests to server. Basic access authentication is the most simple method: a client must pass Authorization HTTP header along with all requests:" |
| VD5 | it-dns-and-proxy, Access (AdGuard Home): the API's security scheme | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, top of file | 2026-12-13 | "'security': - 'basicAuth': []" |
| VD6 | it-dns-and-proxy, Observe (AdGuard Home): the API base path | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, top of file | 2026-12-13 | "'servers': - 'url': '/control'" |
| VD7 | it-dns-and-proxy, Observe (AdGuard Home): `GET /status` | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `paths` | 2026-12-13 | "'/status': 'get': 'tags': - 'global' 'operationId': 'status' 'summary': 'Get DNS server current status and general settings'" |
| VD8 | it-dns-and-proxy, Observe (AdGuard Home): `GET /querylog` | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `paths` | 2026-12-13 | "'/querylog': 'get': 'tags': - 'log' 'operationId': 'queryLog' 'summary': 'Get DNS server query log.'" |
| VD9 | it-dns-and-proxy, Observe (AdGuard Home): `GET /filtering/status` | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `paths` | 2026-12-13 | "'/filtering/status': 'get': 'tags': - 'filtering' 'operationId': 'filteringStatus' 'summary': 'Get filtering parameters'" |
| VD10 | it-dns-and-proxy, Observe (AdGuard Home): `GET /rewrite/list` | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `paths` | 2026-12-13 | "'/rewrite/list': 'get': 'tags': - 'rewrite' 'operationId': 'rewriteList' 'summary': 'Get list of Rewrite rules'" |
| VD11 | it-dns-and-proxy, Observe (AdGuard Home): `GET /clients` | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `paths` | 2026-12-13 | "'/clients': 'get': 'tags': - 'clients' 'operationId': 'clientsStatus' 'summary': 'Get information about configured clients'" |
| VD12 | it-dns-and-proxy, Access and Pitfalls (AdGuard Home): failed logins lock the user | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "auth_attempts" | 2026-12-13 | "Maximum number of failed login attempts a user can do before being blocked. The entire blocking logic is disabled if it equals to 0." |
| VD13 | it-dns-and-proxy, Restore points and Pitfalls (AdGuard Home): the file is overwritten while the service runs | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Configuration file" | 2026-12-13 | "You can modify the file while your AdGuard Home service is not running. Otherwise, any changes to the file will be lost because the running program will overwrite them." |
| VD14 | it-dns-and-proxy, Observe (AdGuard Home): `--check-config` | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Command-line arguments" | 2026-12-13 | "--check-config Check configuration and exit." |
| VD15 | it-dns-and-proxy, Restore points (AdGuard Home): the configuration file path option | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Command-line arguments" | 2026-12-13 | "-c, --config VALUE Path to the config file." |
| VD16 | it-dns-and-proxy, Restore points (AdGuard Home): the working directory option | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Command-line arguments" | 2026-12-13 | "-w, --work-dir VALUE Path to the working directory." |
| VD17 | it-dns-and-proxy, Observe (AdGuard Home): the version option | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Command-line arguments" | 2026-12-13 | "--version Show the version and exit." |
| VD18 | it-dns-and-proxy, Pitfalls (AdGuard Home): what `-s reload` does | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "Command-line arguments" | 2026-12-13 | "./AdGuardHome -s reload command does the following: refresh the runtime clients data from the operating system’s ARP tables; re-read SSL certificate file (if it has changed)." |
| VD19 | it-dns-and-proxy, Observe (AdGuard Home): `-s status` | <https://adguard-dns.io/kb/adguard-home/getting-started/>, section "Service" | 2026-12-13 | "AdGuardHome -s status: Show the current service status." |
| VD20 | it-dns-and-proxy, T2 (AdGuard Home): stop and restart the service | <https://adguard-dns.io/kb/adguard-home/getting-started/>, section "Service" | 2026-12-13 | "AdGuardHome -s stop: Stop the service. AdGuardHome -s restart: Restart the service." |
| VD21 | it-dns-and-proxy, Restore points (AdGuard Home): the default data directory | <https://adguard-dns.io/kb/adguard-home/getting-started/>, section on file systems without `mmap` | 2026-12-13 | "This option will tell AGH to use another directory for all its files instead of the default ./data directory." |
| VD22 | it-dns-and-proxy, Restore points (AdGuard Home): the vendor's update keeps a copy | <https://adguard-dns.io/kb/adguard-home/getting-started/>, section "Automatic update" | 2026-12-13 | "Your current AdGuard Home executable file is saved inside the backup directory along with the current configuration file, so you can revert the changes, if necessary." |
| VD23 | it-dns-and-proxy, Restore points (AdGuard Home in a container): two volumes | <https://github.com/AdguardTeam/AdGuardHome/wiki/Docker>, section "Quick start" | 2026-12-13 | "The image exposes two volumes for data and configuration persistence." |
| VD24 | it-dns-and-proxy, Restore points (AdGuard Home in a container): the volume mapping | <https://github.com/AdguardTeam/AdGuardHome/wiki/Docker>, section "Quick start" | 2026-12-13 | "-v /my/own/workdir:/opt/adguardhome/work" |
| VD25 | it-dns-and-proxy, Restore points (AdGuard Home in a container): the volume mapping | <https://github.com/AdguardTeam/AdGuardHome/wiki/Docker>, section "Quick start" | 2026-12-13 | "-v /my/own/confdir:/opt/adguardhome/conf" |
| VD26 | it-dns-and-proxy, T1 and Pitfalls (AdGuard Home): the list of DNS rewrites in the file is called legacy | <https://adguard-dns.io/kb/adguard-home/configuration/>, section "dns" | 2026-12-13 | "List of legacy DNS rewrites" |
| VD27 | it-dns-and-proxy, T2 and T3 (AdGuard Home): the built-in DHCP server | <https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/openapi/openapi.yaml>, `tags` | 2026-12-13 | "'name': 'dhcp' 'description': 'Built-in DHCP server controls'" |

### Nginx Proxy Manager (rows VN)

Pages (all under <https://nginxproxymanager.com/>): Guide, Setup Instructions, Advanced Configuration, Upgrading, Frequently Asked Questions and the home page. The pages print no product version except in the example image tag, which names `2.17.1` (row VN1); that is the version the example describes, not a statement about the newest release.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VN1 | it-dns-and-proxy, last-checked line: the version the example uses | <https://nginxproxymanager.com/guide/>, section "Quick Setup" | 2026-12-13 | "image: 'jc21/nginx-proxy-manager:2.17.1'" |
| VN2 | it-dns-and-proxy, When to use (Nginx Proxy Manager): what it is | <https://nginxproxymanager.com/guide/>, opening paragraph | 2026-12-13 | "This project comes as a pre-built docker image that enables you to easily forward to your websites running at home or otherwise, including free SSL, without having to know too much about Nginx or Letsencrypt." |
| VN3 | it-dns-and-proxy, T1 and T2 (Nginx Proxy Manager): the kinds of host | <https://nginxproxymanager.com/guide/>, section "Features" | 2026-12-13 | "Easily create forwarding domains, redirections, streams and 404 hosts without knowing anything about Nginx" |
| VN4 | it-dns-and-proxy, T2 (Nginx Proxy Manager): access lists | <https://nginxproxymanager.com/guide/>, section "Features" | 2026-12-13 | "Access Lists and basic HTTP Authentication for your hosts" |
| VN5 | it-dns-and-proxy, Access and Observe (Nginx Proxy Manager): users, permissions, audit log | <https://nginxproxymanager.com/guide/>, section "Features" | 2026-12-13 | "User management, permissions and audit log" |
| VN6 | it-dns-and-proxy, Access (Nginx Proxy Manager): users may view or manage | <https://nginxproxymanager.com/>, home page, "Multiple Users" | 2026-12-13 | "Configure other users to either view or manage their own hosts. Full access permissions are available." |
| VN7 | it-dns-and-proxy, Access (Nginx Proxy Manager): the vendor's own documentation describes no API; one third-party page on the same site does | The ten pages of <https://nginxproxymanager.com/sitemap.xml>: <https://nginxproxymanager.com/guide/>, the home page, Setup, Advanced Configuration, Upgrading, FAQ, Certbot, Screenshots, Third Party, and the tenth, <https://nginxproxymanager.com/third-party/npm-auth-gateway.html> | 2026-12-13 | "Paraphrase (absence): the words API, token and swagger do not occur on nine of the ten pages (the official ones: Guide, home page, Setup, Advanced Configuration, Upgrading, FAQ, Certbot, Screenshots, Third Party) as they were read on 2026-12-13. On the tenth, a third-party tool's page and not the vendor's own documentation, API and token occur and swagger does not (VN24 to VN26). So the vendor's own documentation describes no API and no API credential; absence on a documentation site does not mean absence in the product." |
| VN8 | it-dns-and-proxy, Observe (Nginx Proxy Manager): the admin interface port | <https://nginxproxymanager.com/guide/>, section "Quick Setup" | 2026-12-13 | "When your docker container is running, connect to it on port 81 for the admin interface." |
| VN9 | it-dns-and-proxy, Access (Nginx Proxy Manager): a default admin user | <https://nginxproxymanager.com/setup/>, section "Initial Run" | 2026-12-13 | "A default admin user will be created" |
| VN10 | it-dns-and-proxy, Access and Pitfalls (Nginx Proxy Manager): a startup variable can create the user | <https://nginxproxymanager.com/advanced-config/>, section "Auto Initial User Creation" | 2026-12-13 | "Setting these environment variables will create the default user on startup, skipping the UI first user setup screen:" |
| VN11 | it-dns-and-proxy, Access (Nginx Proxy Manager): keep secrets out of the compose file | <https://nginxproxymanager.com/advanced-config/>, section "Docker File Secrets" | 2026-12-13 | "This image supports the use of Docker secrets to import from files and keep sensitive usernames or passwords from being passed or preserved in plaintext." |
| VN12 | it-dns-and-proxy, Restore points (Nginx Proxy Manager): the two state volumes | <https://nginxproxymanager.com/setup/>, section "Running the App" | 2026-12-13 | "volumes: - ./data:/data - ./letsencrypt:/etc/letsencrypt" |
| VN13 | it-dns-and-proxy, Restore points (Nginx Proxy Manager): the SQLite file is inside the container's data path (the commented example names `/data/database.sqlite`) | <https://nginxproxymanager.com/setup/>, section "Running the App" | 2026-12-13 | "# Uncomment this if you want to change the location of # the SQLite DB file within the container # DB_SQLITE_FILE: "/data/database.sqlite"" |
| VN14 | it-dns-and-proxy, Restore points (Nginx Proxy Manager): an external database is yours to provide | <https://nginxproxymanager.com/setup/>, section "Using MySQL / MariaDB Database" | 2026-12-13 | "If you opt for the MySQL configuration you will have to provide the database server yourself." |
| VN15 | it-dns-and-proxy, Restore points (Nginx Proxy Manager): keys live in the data folder | <https://nginxproxymanager.com/setup/>, section "Initial Run" | 2026-12-13 | "JWT keys will be generated and saved in the data folder" |
| VN16 | it-dns-and-proxy, T3 (Nginx Proxy Manager): the upgrade commands | <https://nginxproxymanager.com/upgrading/>, page body | 2026-12-13 | "docker compose pull docker compose up -d" |
| VN17 | it-dns-and-proxy, T3 and Pitfalls (Nginx Proxy Manager): an upgrade changes the database | <https://nginxproxymanager.com/upgrading/>, page body | 2026-12-13 | "This project will automatically update any databases or other requirements so you don't have to follow any crazy instructions." |
| VN18 | it-dns-and-proxy, Plan checklist (Nginx Proxy Manager): release notes hold upgrade steps | <https://nginxproxymanager.com/upgrading/>, page body | 2026-12-13 | "See the list of releases for any upgrade steps specific to each release." |
| VN19 | it-dns-and-proxy, T2 (Nginx Proxy Manager): custom configuration snippets | <https://nginxproxymanager.com/advanced-config/>, section "Custom Nginx Configurations" | 2026-12-13 | "You can add your custom configuration snippet files at /data/nginx/custom as follow:" |
| VN20 | it-dns-and-proxy, Pitfalls (Nginx Proxy Manager): an access list on the admin interface's own host | <https://nginxproxymanager.com/faq/>, FAQ | 2026-12-13 | "Having an Access Control List (ACL) with username and password requires the browser to always send this username and password in the Authorization header on each request." |
| VN21 | it-dns-and-proxy, Pitfalls (Nginx Proxy Manager): running as another user | <https://nginxproxymanager.com/advanced-config/>, section "Running processes as a user/group" | 2026-12-13 | "This may have the side effect of a failed container start due to permission denied trying to open port 80 on some systems." |
| VN22 | it-dns-and-proxy, Verify (Nginx Proxy Manager): the health check is opt-in | <https://nginxproxymanager.com/advanced-config/>, section "Docker Healthcheck" | 2026-12-13 | "The Dockerfile that builds this project does not include a HEALTHCHECK but you can opt in to this feature by adding the following to the service in your docker-compose.yml file:" |
| VN23 | it-dns-and-proxy, Observe (Nginx Proxy Manager): logs rotate | <https://nginxproxymanager.com/advanced-config/>, section "Customising logrotate settings" | 2026-12-13 | "By default, NPM rotates the access- and error logs weekly and keeps 4 and 10 log files respectively." |
| VN24 | it-dns-and-proxy, Access (Nginx Proxy Manager): a REST API exists (a third-party tool's page, not the vendor's own documentation) | <https://nginxproxymanager.com/third-party/npm-auth-gateway.html>, section "What It Does"; a page about the NPM Auth Gateway, a third-party tool | 2026-12-13 | "the gateway only reads and writes through NPM's REST API" |
| VN25 | it-dns-and-proxy, Access (Nginx Proxy Manager): the API is on the admin port (a third-party tool's page, not the vendor's own documentation) | <https://nginxproxymanager.com/third-party/npm-auth-gateway.html>, section "How It Works", architecture diagram | 2026-12-13 | "NPM REST API (:81)" |
| VN26 | it-dns-and-proxy, Access (Nginx Proxy Manager): a token is requested to authenticate (a third-party tool's page, not the vendor's own documentation; it says nothing about what a token may do or how to limit one) | <https://nginxproxymanager.com/third-party/npm-auth-gateway.html>, section "NPM API Endpoints Used", first row, columns Endpoint and Purpose | 2026-12-13 | "POST /api/tokens Authentication" |

## What is not grounded

Some statements in this project are the author's reasoning or choice, not a sourced fact: the roles, the four tiers and their examples, the six classification questions, the four reviews, the two-token pattern, the card fields, the thresholds of the decision table, the ladder, and the illustrative costs in [ADOPTION.md](ADOPTION.md). They are marked as defaults where they appear. If you disagree, change them.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

### Backup and restore tests (rows VB) — cross-product, facts not already in another vendor row

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VB1 | it-backup-restore, T0: backup report contents and what it names | method wording; each listed location cites its product row | 2026-12-13 | **Paraphrase (method):** a backup report is a T0 read-only record: it names every system, the artifact taken per kind (configuration, state, data), where it is stored, when it was taken, and how its existence is shown. It changes nothing. |
| VB2 | it-backup-restore, T1: restore TEST into scratch space never touches the original | method wording; Proxmox restored-guest identity rows VP43-VP46; TrueNAS clone row VT19 | 2026-12-13 | **Paraphrase (method):** the restore test restores into scratch space and must never touch the production original; a restored copy must not join the production network. Proxmox: restored VMs get `--unique` (new random ethernet address) and default `--start 0` (VP45); TrueNAS: clone a snapshot to a new dataset instead of rolling back production data (VT19). |
| VB3 | it-backup-restore, T3: real restore over live data is runbook-only | method wording; VP43-VP46 restore over existing guest overwrites (VP44); VH12 restore overwrites parts | 2026-12-13 | **Paraphrase (method):** a real restore over live data is T3: prepare the runbook; the human runs it. Proxmox restores over an existing guest overwrite it (VP44); Home Assistant restore overwrites the parts chosen (VH12). |
| VB4 | it-backup-restore, per-kind backup mapping | VP15-VP16 (Proxmox guests), VT15-VT16 (TrueNAS config), VH9-VH10 (Home Assistant), VK14-VK15 (Docker volumes), VU1-VU3 (Ubuntu /etc) | 2026-12-13 | **Paraphrase (method, per-kind):** back up: hypervisor guests (configuration + all data, VP30), storage pool config and datasets (VT15-VT16; datasets per system kind), containers' named volumes (VK14-VK15); home automation controller config and history (VH9-VH10; external databases excluded VH10), and Linux host /etc plus package state (VU1-VU3). Log files are rebuilt, not backed up (VH10). |
| VB5 | it-backup-restore, isolation precaution wording | method wording | 2026-12-13 | **Paraphrase (method):** after a restore test, never attach the restored copy to the production network until its identity (addresses, MAC, credentials, MAC-based licenses) has been changed and verified. |
| VB6 | it-backup-restore, T0 backup report example fields | method wording; citation style of VP/VT/VH/VK/VU rows | 2026-12-13 | **Paraphrase (method):** example report rows: `kind=hypervisor-guest; artifact=/mnt/backup/vzdump-...; shown by pvesm list <STORAGE_ID> --vmid <VMID> (VP27)`; `kind=storage-config; artifact=/path/config-2026-12-13.tar; shown by ls -l of the download directory (VT15)`; `kind=home-assistant; artifact=backups/*.tar in the configuration directory (VH9)`; `kind=docker-volume; artifact=backup.tar; shown by tar tf backup.tar (VK14)`; `kind=linux-host; artifact=/etc etckeeper commit; shown by sudo etckeeper vcs log /etc (VU3)`. |
## Twingate (rows VZ)

Pages: Admin API overview <https://www.twingate.com/docs/api-overview> (GraphQL Admin API; endpoint, method, header; token generation; permission levels; allowed ranges; throttling; API schema/introspection; Terraform provider; the docs print no product version and the Admin API is SaaS); GraphQL schema <https://www.twingate.com/docs/api>; Admins <https://www.twingate.com/docs/admins> (Admin Console roles Viewer/DevOps/Helpdesk and the block on limited-role edits); Connector health checks <https://www.twingate.com/docs/connector-health-checks> (twingate-connectorctl health; health checks only report the service, not connectivity); Updating Connectors <https://www.twingate.com/docs/upgrading-connectors> (update one connector at a time in a redundant pair; keep the same access and refresh tokens); Docker connectors <https://www.twingate.com/docs/docker> (`docker exec twingate-connector ./connectord --version`); Connector Best Practices <https://www.twingate.com/docs/connector-best-practices> (minimum two Connectors per Remote Network; unique token pair per Connector); Twingate Security <https://www.twingate.com/docs/twingate-security> (automated daily backups of the customer database); Deployment Automation <https://www.twingate.com/docs/deployment-semi-automation> (connector access and refresh tokens are secrets); Connector Changelog <https://www.twingate.com/changelog/connector> (newest entry 1.98.0, 9 Dec 2026). The Admin API is SaaS: the docs print no on-prem product version.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VZ1 | it-zero-trust-access, last-checked line: the Admin API is GraphQL SaaS with no on-prem version printed by the docs | <https://www.twingate.com/docs/api-overview>, section "Overview" | 2026-12-13 | "Twingate provides an Admin API that is GraphQL-based, allowing you to manage your Twingate network programmatically." |
| VZ2 | it-zero-trust-access, Observe: GraphQL introspection for the schema | <https://www.twingate.com/docs/api-overview>, section "API schema" | 2026-12-13 | "The API schema (both the available endpoints and type definitions) can be retrieved by introspection." |
| VZ3 | it-zero-trust-access, Access and Observe: the Admin API endpoint, header and curl example | <https://www.twingate.com/docs/api-overview>, section "Quick reference" | 2026-12-13 | "Endpoint `https://<subdomain>.twingate.com/api/graphql/` | Method `POST` | Header `X-API-KEY: <your API token>`" |
| VZ4 | it-zero-trust-access, Access: generate, disable and enable a token | <https://www.twingate.com/docs/api-overview>, section "Getting started" | 2026-12-13 | "To access the GraphQL endpoint for your Twingate network, generate an API token: sign in to the Admin Console and navigate to Settings > API > Generate Token." |
| VZ5 | it-zero-trust-access and it-backup-restore, Access: the read-only token level | <https://www.twingate.com/docs/api-overview>, section "Token permissions" | 2026-12-13 | "`Read only` | Read access to everything the API exposes. |" |
| VZ6 | it-zero-trust-access and it-backup-restore, Access: the write/provision levels and least privilege | <https://www.twingate.com/docs/api-overview>, section "Token permissions" | 2026-12-13 | "`Read & Write` | Creating, updating, and deleting. |" |
| VZ7 | it-zero-trust-access, Access and Pitfalls: allowed ranges and 401/403 | <https://www.twingate.com/docs/api-overview>, section "Allowed ranges" | 2026-12-13 | "Requests made from an address outside a token's allowed ranges fail authentication." |
| VZ8 | it-zero-trust-access, Verify: throttling returns 429 | <https://www.twingate.com/docs/api-overview>, section "API throttling" | 2026-12-13 | "If a limit is reached within a 1-minute window, Twingate returns a `429` response status code." |
| VZ10 | it-zero-trust-access, Access: Admin Console role changes blocked for limited roles | <https://www.twingate.com/docs/admins>, section "Admins" | 2026-12-13 | "If an admin with a limited role attempts to edit a setting their role doesn't permit, the Admin Console blocks the change and displays the error message below." |
| VZ14 | it-zero-trust-access, Restore points: redundant connector pair | <https://www.twingate.com/docs/connector-best-practices>, section "Connector Best Practices" | 2026-12-13 | "For redundancy, always deploy a minimum of two Connectors per Remote Network." |
| VZ15 | it-zero-trust-access, Restore points: Terraform state via the provider | <https://www.twingate.com/docs/api-overview>, section "Terraform provider" | 2026-12-13 | "Twingate's Terraform provider uses the Twingate API to automatically provision Twingate constructs such as Connectors and Resources." |
| VZ16 | it-zero-trust-access, T2 and Pitfalls: upgrade one connector at a time | <https://www.twingate.com/docs/upgrading-connectors>, section "Keeping Connectors Current" | 2026-12-13 | "Update one Connector at a time in a redundant pair." |
| VZ17 | it-zero-trust-access, Pitfalls: keep the same access and refresh tokens | <https://www.twingate.com/docs/upgrading-connectors>, section "Keeping Connectors Current" | 2026-12-13 | "Maintain the same access and refresh tokens when upgrading a Connector." |
| VZ18 | it-zero-trust-access, Pitfalls: unique token pair per connector | <https://www.twingate.com/docs/connector-best-practices>, section "Connector Best Practices" | 2026-12-13 | "Each Connector must be provisioned with a unique pair of tokens." |
| VZ19 | it-zero-trust-access, Observe: connector health check command | <https://www.twingate.com/docs/connector-health-checks>, section "Connector Health Checks" | 2026-12-13 | "Run `twingate-connectorctl health` to run a health check." |
| VZ20 | it-zero-trust-access, Observe: health shows service state only, not Twingate connectivity | <https://www.twingate.com/docs/connector-health-checks>, section "Connector Health Checks" | 2026-12-13 | "Health checks only return unhealthy if the Connector service is not running correctly. They do not check if network connectivity has been established to Twingate's infrastructure." |
| VZ21 | it-zero-trust-access, Observe: connector version from the container | <https://www.twingate.com/docs/docker>, section "Checking the Connector Version" | 2026-12-13 | "docker exec twingate-connector ./connectord --version" |
| VZ22 | it-zero-trust-access, Observe: the connector environment variable names (an observation, not a quotation; no skill claim rests on it) | <https://raw.githubusercontent.com/Twingate-Solutions/twingate-assistant/main/skills/twingate-connectors/references/docker.md> (the Twingate-Solutions "twingate-assistant" repository, a vendor-adjacent repository, not Twingate's documentation site), section "Configuration Values" | 2026-12-13 | Observation, no quotation: the file names the token variables TWINGATE_ACCESS_TOKEN and TWINGATE_REFRESH_TOKEN; it says nothing about protecting them. |
| VZ24 | it-zero-trust-access and it-backup-restore, Limits: no customer-facing config backup; vendor-side daily backups cover Twingate's database only | <https://www.twingate.com/docs/twingate-security>, section "Data Backups" | 2026-12-13 | "Automated, daily backups are made of our customer database. Backups are stored for a limited period for disaster recovery purposes and are regularly tested." |
| VZ25 | it-zero-trust-access, Access and Limits: connector access and refresh tokens are secrets | <https://www.twingate.com/docs/deployment-semi-automation>, section "Connector deployment parameters" | 2026-12-13 | "TWINGATE_ACCESS_TOKEN is an authentication token specific to the Connector being deployed. This should be treated as a secret and never checked into source control. TWINGATE_REFRESH_TOKEN is an authentication refresh token specific to the Connector being deployed. This should similarly be treated as a secret." |

## TrueNAS (rows VT)

Pages: 25.10 (Goldeye) Version Notes <https://www.truenas.com/docs/scale/25.10/gettingstarted/versionnotes/> (prints "TrueNAS 25.10.8"; notes the REST API removed in TrueNAS 27); Role-Based Access Control <https://api.truenas.com/v25.10/rbac.html> (predefined group roles FULL_ADMIN, READONLY_ADMIN, individual roles); User API Keys Screen <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/> (key shown once, password-equivalent, not subject to 2FA); JSON-RPC 2.0 over WebSocket API <https://api.truenas.com/v25.10/jsonrpc.html> (system.info example request); API methods <https://api.truenas.com/v25.10/api_methods_pool.query.html> (POOL_READ), <https://api.truenas.com/v25.10/api_methods_pool.snapshot.query.html> (SNAPSHOT_READ), <https://api.truenas.com/v25.10/api_methods_pool.snapshot.create.html> (SNAPSHOT_WRITE), <https://api.truenas.com/v25.10/api_methods_system.info.html> (READONLY_ADMIN), <https://api.truenas.com/v25.10/api_methods_config.save.html> (FULL_ADMIN, secretseed), <https://api.truenas.com/v25.10/api_methods_api_key.create.html> (expires_at), <https://api.truenas.com/v25.10/api_methods_pool.remove.html> and <https://api.truenas.com/v25.10/api_methods_pool.dataset.delete.html> (POOL_WRITE / DATASET_DELETE); Data Collection / usage.gather <https://www.truenas.com/docs/scale/25.10/gettingstarted/useragreements/datacollectionstatement/> (`midclt call usage.gather`); Creating Snapshots and Managing Snapshots <https://www.truenas.com/docs/scale/25.10/scaletutorials/datasets/creatingsnapshots/> and <https://www.truenas.com/docs/scale/25.10/scaletutorials/datasets/managesnapshotsscale/> (read-only point-in-time snapshots, rollback dangerous, clone to new dataset); Delete Window <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/> ("Delete Dataset deletes the dataset and all data it contains"); Boot Environment <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/> (boot environments list updates; updates create a new boot environment); Update Screen <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/> (Install Update starts the update process); Periodic Snapshot Tasks <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/> (schedule read-only copies). Product: TrueNAS SCALE 25.10 (Goldeye), latest 25.10.8.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VT1 | it-truenas and it-backup-restore, last-checked line: version the documentation describes | <https://www.truenas.com/docs/scale/25.10/gettingstarted/versionnotes/>, section "Notable Changes and Known Issues" | 2026-12-13 | "The TrueNAS team is pleased to release TrueNAS 25.10.8!" |
| VT2 | it-truenas and it-backup-restore, Access: the read-only role | <https://api.truenas.com/v25.10/rbac.html>, table "Predefined Group Roles" | 2026-12-13 | "`READONLY_ADMIN` | Read-only access across all subsystems | All `*_READ` individual roles |" |
| VT3 | it-truenas, Access: a key can expire | <https://api.truenas.com/v25.10/api_methods_api_key.create.html>, field `expires_at` | 2026-12-13 | "Expiration timestamp for the API key or `null` for no expiration." |
| VT4 | it-truenas, Access: the key string is shown once | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "User API Keys Screen" | 2026-12-13 | "TrueNAS displays the key string only once, in the **API Key** confirmation dialog, immediately after creation." |
| VT5 | it-truenas and it-backup-restore, Access: the credential/protocol type | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "API Documentation" | 2026-12-13 | "TrueNAS (25.04 and later) uses a versioned JSON-RPC 2.0 over WebSocket API." |
| VT6 | it-truenas and it-backup-restore, Access: keys are password-equivalent | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "User API Keys Screen" | 2026-12-13 | "User-linked API keys allow password-equivalent access to the TrueNAS middleware." |
| VT7 | it-truenas, Observe: system.info requires READONLY_ADMIN | <https://api.truenas.com/v25.10/api_methods_system.info.html>, section "Required roles" | 2026-12-13 | "Required roles: READONLY_ADMIN" |
| VT8 | it-truenas, Observe: pool.query requires POOL_READ | <https://api.truenas.com/v25.10/api_methods_pool.query.html>, section "Required roles" | 2026-12-13 | "Required roles: POOL_READ" |
| VT9 | it-truenas, Observe and Restore points: pool.snapshot.query requires SNAPSHOT_READ | <https://api.truenas.com/v25.10/api_methods_pool.snapshot.query.html>, section "Required roles" | 2026-12-13 | "Required roles: SNAPSHOT_READ" |
| VT10 | it-truenas, Restore points and T2: pool.snapshot.create requires SNAPSHOT_WRITE | <https://api.truenas.com/v25.10/api_methods_pool.snapshot.create.html>, section "Required roles" | 2026-12-13 | "Take a snapshot from a given dataset." |
| VT11 | it-truenas, Limits: the REST API removed in TrueNAS 27 | <https://www.truenas.com/docs/scale/27/gettingstarted/versionnotes/>, section "API Changes" | 2026-12-13 | "TrueNAS 27 removes the deprecated REST API and modernizes the JSON-RPC 2.0 WebSocket API with improved authentication methods, including SCRAM-SHA-512 mutual authentication for API keys." |
| VT12 | it-truenas, Observe: the JSON-RPC request structure | <https://api.truenas.com/v25.10/jsonrpc.html>, section "Example Request" | 2026-12-13 | "{ "jsonrpc": "2.0", "id": 1, "method": "system.info", "params": [] }" |
| VT14 | it-truenas, Observe: usage.gather from shell | <https://www.truenas.com/docs/scale/25.10/gettingstarted/useragreements/datacollectionstatement/>, section "Reviewing Usage Collection" | 2026-12-13 | "To review system usage data collected by TrueNAS, access the system shell via SSH or the console and enter `midclt call usage.gather`." |
| VT15 | it-truenas and it-backup-restore, Restore points: config.save needs FULL_ADMIN | <https://api.truenas.com/v25.10/api_methods_config.save.html>, section "Required roles" | 2026-12-13 | "Create a tar file of security-sensitive information." |
| VT16 | it-truenas and it-backup-restore, Restore points and Pitfalls: secret seed needed to decrypt | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Save Configuration Settings Window" | 2026-12-13 | "The secret seed is used to decrypt encrypted fields in the TrueNAS configuration database." ... "When a config file is restored without the secret seed, encrypted fields are set to empty values." |
| VT17 | it-truenas and it-backup-restore, Restore points: snapshots are read-only point-in-time copies | <https://www.truenas.com/docs/scale/25.10/scaletutorials/datasets/creatingsnapshots/>, section "Creating Snapshots" | 2026-12-13 | "A snapshot provides a read only point-in-time copy of a file system or volume." |
| VT18 | it-truenas and it-backup-restore, T3 and Pitfalls: rollback is dangerous and breaks replication | <https://www.truenas.com/docs/scale/25.10/scaletutorials/datasets/managesnapshotsscale/>, section "Using Rollback to Revert a Dataset" | 2026-12-13 | "Rollback is a dangerous operation that causes any configured replication tasks to fail." |
| VT19 | it-truenas and it-backup-restore, Restore points and T1: clone instead of rolling back | <https://www.truenas.com/docs/scale/25.10/scaletutorials/datasets/managesnapshotsscale/>, section "Using Rollback to Revert a Dataset" | 2026-12-13 | "A less disruptive method to restore data from a point in time is to clone a specific snapshot as a new dataset" |
| VT20 | it-truenas, T3: deleting a dataset deletes its data | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Delete Window" | 2026-12-13 | "Delete Dataset deletes the dataset and all data it contains." |
| VT21 | it-truenas and it-backup-restore, Restore points: boot environments list updates | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Boot Environment" | 2026-12-13 | "The Boot Environment screen lists boot environments created by updates performed on the system." |
| VT22 | it-truenas, T3 and Pitfalls: save config before a major upgrade | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Update Screen" | 2026-12-13 | "Install Update starts the update process." |
| VT24 | it-truenas and it-backup-restore, Access: READONLY_ADMIN expands into every read role | <https://api.truenas.com/v25.10/rbac.html>, section "READONLY_ADMIN" | 2026-12-13 | "`READONLY_ADMIN` expands into every `*_READ` individual role defined in the system." |
| VT25 | it-truenas and it-backup-restore, Restore points: boot environment carries forward core config only | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Boot Environment" | 2026-12-13 | "System updates create a new boot environment and carry forward core configuration, but other state changes do not carry forward to new environments." |
| VT28 | it-truenas and it-backup-restore, T2: periodic snapshot tasks schedule read-only copies | <https://cdn.truenas.com/docs/scale/25.10/printview/scaleuireference/>, section "Periodic Snapshot Tasks" | 2026-12-13 | "A periodic snapshot task allows scheduling the creation of read only versions of pools and datasets at a given point in time." |

## Docker (rows VK)

Pages: Docker Engine version 29 release notes <https://docs.docker.com/engine/release-notes/> (prints "29.10.2", 2026-12-10); Linux post-installation <https://docs.docker.com/engine/install/linux-postinstall/> (docker group grants root-level privileges); Docker Engine security <https://docs.docker.com/engine/security/> ("only trusted users should be allowed to control your Docker daemon"); Protect the Docker daemon socket <https://docs.docker.com/engine/security/protect-access/> (TLS keys give root access to the machine hosting the daemon); Volumes <https://docs.docker.com/engine/storage/volumes/> (back up a volume with --volumes-from and tar; volumes persist after container removal); docker compose ps <https://docs.docker.com/reference/cli/docker/compose/ps/>, docker compose logs <https://docs.docker.com/reference/cli/docker/compose/logs/>, docker compose config <https://docs.docker.com/reference/cli/docker/compose/config/>, docker compose ls <https://docs.docker.com/reference/cli/docker/compose/ls/>, docker compose down <https://docs.docker.com/reference/cli/docker/compose/down/>, docker compose restart <https://docs.docker.com/reference/cli/docker/compose/restart/>, docker container ls <https://docs.docker.com/reference/cli/docker/container/ls/>, docker container inspect <https://docs.docker.com/reference/cli/docker/container/inspect/>, docker system info <https://docs.docker.com/reference/cli/docker/system/info/>, docker system df <https://docs.docker.com/reference/cli/docker/system/df/>, docker volume ls <https://docs.docker.com/reference/cli/docker/volume/ls/>, docker volume inspect <https://docs.docker.com/reference/cli/docker/volume/inspect/>, docker volume prune <https://docs.docker.com/reference/cli/docker/volume/prune/>, docker volume rm <https://docs.docker.com/reference/cli/docker/volume/rm/>, Compose file reference <https://docs.docker.com/reference/compose-file/>, environment variables <https://docs.docker.com/compose/gettingstarted/>. Product: Docker Engine 29.10.2 (2026-12-10).

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VK1 | it-docker-stacks and it-backup-restore, last-checked line: version the documentation describes | <https://docs.docker.com/engine/release-notes/>, section "29.10.2" | 2026-12-13 | "29.10.2 2026-12-10" |
| VK2 | it-docker-stacks and it-backup-restore, Access: daemon access is all-or-nothing | <https://docs.docker.com/engine/security/>, section "Docker daemon attack surface" | 2026-12-13 | "only trusted users should be allowed to control your Docker daemon." |
| VK3 | it-docker-stacks and it-backup-restore, Access: the docker group grants root-level privileges | <https://docs.docker.com/engine/install/linux-postinstall/>, section "Manage Docker as a non-root user" | 2026-12-13 | "The `docker` group grants root-level privileges to the user." |
| VK4 | it-docker-stacks and it-backup-restore, Access: TLS keys give root access to the daemon host | <https://docs.docker.com/engine/security/protect-access/>, section "Use TLS (HTTPS) to protect the Docker daemon socket" | 2026-12-13 | "anyone with the keys can give any instructions to your Docker daemon, giving them root access to the machine hosting the daemon." |
| VK5 | it-docker-stacks, Observe: docker compose ps lists containers with status and ports | <https://docs.docker.com/reference/cli/docker/compose/ps/>, section "Description" | 2026-12-13 | "Lists containers for a Compose project, with current status and exposed ports." |
| VK6 | it-docker-stacks, Observe: docker compose logs displays log output | <https://docs.docker.com/reference/cli/docker/compose/logs/>, section "Description" | 2026-12-13 | "Displays log output from services" |
| VK7 | it-docker-stacks, Observe and Restore points: docker compose config renders the data model | <https://docs.docker.com/reference/cli/docker/compose/config/>, section "Description" | 2026-12-13 | "docker compose config renders the actual data model to be applied on the Docker Engine. It merges the Compose files set by `-f` flags, resolves variables in the Compose file, and expands short-notation into the canonical format." |
| VK8 | it-docker-stacks, Observe: docker container ls lists containers | <https://docs.docker.com/reference/cli/docker/container/ls/>, section "Description" | 2026-12-13 | "List containers" |
| VK9 | it-docker-stacks, Observe: docker container inspect displays detailed information | <https://docs.docker.com/reference/cli/docker/container/inspect/>, section "Description" | 2026-12-13 | "Display detailed information on one or more containers" |
| VK10 | it-docker-stacks, Observe and Verify: docker system info displays system-wide information | <https://docs.docker.com/reference/cli/docker/system/info/>, section "Description" | 2026-12-13 | "This command displays system wide information regarding the Docker installation." |
| VK11 | it-docker-stacks, Observe: docker volume ls lists all volumes | <https://docs.docker.com/reference/cli/docker/volume/ls/>, section "Description" | 2026-12-13 | "List all the volumes known to Docker." |
| VK12 | it-docker-stacks, Observe: docker volume inspect returns information about a volume | <https://docs.docker.com/reference/cli/docker/volume/inspect/>, section "Description" | 2026-12-13 | "Returns information about a volume." |
| VK13 | it-docker-stacks, Observe and Verify: docker system df shows disk space used | <https://docs.docker.com/reference/cli/docker/system/df/>, section "Description" | 2026-12-13 | "The `docker system df` command displays information regarding the amount of disk space used by the Docker daemon." |
| VK14 | it-docker-stacks and it-backup-restore, Restore points: back up a volume with tar via --volumes-from | <https://docs.docker.com/engine/storage/volumes/>, section "Back up a volume" | 2026-12-13 | "$ docker run --rm --volumes-from dbstore -v $(pwd):/backup ubuntu tar cvf /backup/backup.tar /dbdata" |
| VK15 | it-docker-stacks and it-backup-restore, Restore points: restore by un-tarring into a fresh container's volume | <https://docs.docker.com/engine/storage/volumes/>, section "Restore volume from a backup" | 2026-12-13 | "$ docker run --rm --volumes-from dbstore2 -v $(pwd):/backup ubuntu bash -c \"cd /dbdata && tar xvf /backup/backup.tar --strip 1\"" |
| VK16 | it-docker-stacks, T3 and Pitfalls: docker volume prune removes unused volumes | <https://docs.docker.com/reference/cli/docker/volume/prune/>, section "Description" | 2026-12-13 | "Remove all unused local volumes. Unused local volumes are those which are not referenced by any containers." |
| VK17 | it-docker-stacks, T3: docker compose down -v removes named volumes | <https://docs.docker.com/reference/cli/docker/compose/down/>, section "Options" | 2026-12-13 | "`-v`, `--volumes` | Remove named volumes declared in the `volumes` section of the Compose file and anonymous volumes attached to containers |" |
| VK18 | it-docker-stacks, T2 and Pitfalls: compose restart does not apply compose-file changes | <https://docs.docker.com/reference/cli/docker/compose/restart/>, section "Description" | 2026-12-13 | "If you make changes to your `compose.yml` configuration, these changes are not reflected after running this command." |
| VK19 | it-docker-stacks, T3 and Pitfalls: docker volume rm refuses a volume in use | <https://docs.docker.com/reference/cli/docker/volume/rm/>, section "Description" | 2026-12-13 | "Remove one or more volumes. You can't remove a volume that's in use by a container." |
| VK20 | it-docker-stacks and it-backup-restore, Restore points: compose.yaml plus .env is the deployable state | <https://docs.docker.com/compose/gettingstarted/>, section "Create a `.env` file" | 2026-12-13 | "Compose automatically reads `.env` and makes these values available for interpolation in your `compose.yaml`." |
| VK21 | it-docker-stacks and it-backup-restore, Access: read-only appears only for mounts | <https://docs.docker.com/engine/storage/volumes/>, section "Options for --mount" | 2026-12-13 | "`readonly`, `ro` | If present, causes the volume to be mounted into the container as read-only. |" |

## Home Assistant (rows VH)

Pages: REST API <https://developers.home-assistant.io/docs/api/rest> (auth with long-lived token; endpoints GET /api/, /api/config, /api/core/state, /api/states; Admin-marked check_config; published 2026-10-16); Backups <https://www.home-assistant.io/common-tasks/general/backups/> (encrypted .tar archives; local /backup on OS or backups folder of config directory for Container installs; manual backup; what a backup contains/excludes — history excluded for external MariaDB/PostgreSQL, log files and .cache excluded; restore overwrites chosen parts; emergency key); Updating <https://www.home-assistant.io/common-tasks/general/updating/> (backup before update); Permissions <https://contributors.home-assistant.io/core/internals/permissions/> (three built-in groups: Administrators, Users and Read only; read-only policy); Supervisor/Core endpoints <https://contributors.home-assistant.io/apps/supervisor-api/> (logs need admin role). Product: Home Assistant 2026.12.x series (release blog 2026.12, 2 Dec 2026; version key in /api/config responses).

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VH1 | it-home-assistant and it-backup-restore, last-checked line: version the docs describe | <https://developers.home-assistant.io/docs/api/rest>, section "Authentication" | 2026-12-13 | "The HTTP endpoints under /api/ to read states, call actions, fire events, and render templates, with the permissions each one needs." |
| VH2 | it-home-assistant, Access: the long-lived bearer token | <https://developers.home-assistant.io/docs/api/rest>, section "Authentication" | 2026-12-13 | "Every request needs an access token in the `Authorization` header. For a script, create a long-lived access token on your profile, under Security." |
| VH3 | it-home-assistant and it-backup-restore, Access: create a token on the profile | <https://developers.home-assistant.io/docs/api/rest>, section "Authentication" | 2026-12-13 | "For a script, create a long-lived access token on your profile, under Security." |
| VH4 | it-home-assistant, Access and Pitfalls: Admin-marked endpoints | <https://developers.home-assistant.io/docs/api/rest>, section "Authentication" | 2026-12-13 | "Some endpoints need an administrator. They are marked Admin below." |
| VH5 | it-home-assistant, Observe and Limits: version in /api/config | <https://developers.home-assistant.io/docs/api/rest>, section "GET /api/config" | 2026-12-13 | "Returns the core configuration: location, units, time zone, version, loaded components, and more." |
| VH6 | it-home-assistant, Observe and Verify: GET /api/core/state | <https://developers.home-assistant.io/docs/api/rest>, section "GET /api/core/state" | 2026-12-13 | "Returns whether core is running, and whether a database migration is in progress." |
| VH7 | it-home-assistant, Observe and Verify: GET /api/states | <https://developers.home-assistant.io/docs/api/rest>, section "GET /api/states" | 2026-12-13 | "Returns all states the user may read, as a list of state objects." |
| VH8 | it-home-assistant, Observe: POST /api/config/core/check_config is Admin | <https://developers.home-assistant.io/docs/api/rest>, section "POST /api/config/core/check_config" | 2026-12-13 | "Admin. Checks `configuration.yaml`. Returns `result` (`valid` or `invalid`), and `errors` and `warnings` as text, or `null`." |
| VH9 | it-home-assistant and it-backup-restore, Restore points: encrypted .tar backups stored locally | <https://www.home-assistant.io/common-tasks/general/backups/>, section "What a backup contains and where it's stored" | 2026-12-13 | "Backups are encrypted by default and stored in a compressed archive file (.tar)." |
| VH10 | it-home-assistant and it-backup-restore, Restore points and Pitfalls: external databases and caches excluded | <https://www.home-assistant.io/common-tasks/general/backups/>, section "What a backup contains and where it's stored" | 2026-12-13 | "If you use a MariaDB or PostgreSQL database on another system, that database isn't included." |
| VH11 | it-home-assistant, Restore points: create a manual backup | <https://www.home-assistant.io/common-tasks/general/backups/>, section "Creating a manual backup" | 2026-12-13 | "Select `Manual backup`." |
| VH12 | it-home-assistant and it-backup-restore, T3 and Pitfalls: restore overwrites chosen parts | <https://www.home-assistant.io/actions/hassio.restore_partial/>, section "Restore from partial backup" | 2026-12-13 | "Restoring overwrites the parts you select with the contents of the backup." |
| VH13 | it-home-assistant and it-backup-restore, Restore points: encryption key required | <https://www.home-assistant.io/common-tasks/general/backups/>, section "Setting up an automatic backup process" | 2026-12-13 | "You need the encryption key in the emergency kit to restore your backups." |
| VH14 | it-home-assistant, T3: back up before updating | <https://www.home-assistant.io/common-tasks/general/backups/>, section "Backup preference when updating" | 2026-12-13 | "It defines whether Home Assistant creates a backup before an update." |
| VH15 | it-home-assistant and it-backup-restore, Access and Pitfalls: logs need administrator rights | <https://contributors.home-assistant.io/apps/supervisor-api/core/>, section "Home Assistant Core endpoints" | 2026-12-13 | "`GET /core/logs` ... To use these, your app needs `hassio_api: true` and the `homeassistant`, `manager`, or `admin` role." |
| VH16 | it-home-assistant and it-backup-restore, Access: read-only token/group assignment unknown | <https://contributors.home-assistant.io/core/internals/permissions/>, table "The three built-in groups" | 2026-12-13 | "`Read only` | `{"entities": {"all": {"read": True}}}` |" |

## Ubuntu (rows VU)

Pages: Managing your software <https://ubuntu.com/server/docs/tutorial/managing-software/> (apt list --upgradable on 26.04 "resolute"); etckeeper <https://ubuntu.com/server/docs/how-to/backups/install-etckeeper/> (sudo apt install etckeeper; daily autocommit; sudo etckeeper commit; sudo etckeeper vcs log); Configuring networks <https://ubuntu.com/server/docs/explanation/networking/configuring-networks/> (sudo netplan status -a; resolvectl status); OpenSSH server <https://ubuntu.com/server/docs/how-to/security/openssh-server/> (sudo sshd -t before restart; /etc/ssh/sshd_config); Firewall <https://ubuntu.com/server/docs/how-to/security/firewalls/> (sudo ufw enable; sudo ufw allow 22); Manage systemd units with systemctl <https://ubuntu.com/os/docs/latest/how-to/system-management/system-services/manage-units-with-systemctl/> (systemctl status; journalctl -u); How to manage logical volumes <https://ubuntu.com/server/docs/how-to/storage/manage-logical-volumes/> (sudo lvcreate --snapshot --name lv_snapshot --size 5g foo/bar; snapshot only stores changed blocks); How to upgrade your Ubuntu release <https://ubuntu.com/server/docs/how-to-upgrade-your-release> (do-release-upgrade; /run/reboot-required); Synchronize time using timedatectl and timesyncd <https://ubuntu.com/server/docs/how-to/networking/timedatectl-and-timesyncd/> (timedatectl status; System clock synchronized); df manpage <https://manpages.ubuntu.com/manpages/resolute/man1/df.1.html> (df displays space available; -h human-readable); os-release manpage <https://manpages.ubuntu.com/manpages/resolute/man5/os-release.5.html> (/etc/os-release holds operating system identification data). Product: Ubuntu Server 26.04 LTS ("resolute").

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| VU1 | it-linux-host and it-backup-restore, Restore points: install and initialize etckeeper | <https://ubuntu.com/server/docs/how-to/backups/install-etckeeper/>, section "Install etckeeper" | 2026-12-13 | "Install `etckeeper` by entering the following in a terminal: `sudo apt install etckeeper`" |
| VU2 | it-linux-host and it-backup-restore, Restore points: commit /etc before a change | <https://ubuntu.com/server/docs/how-to/backups/install-etckeeper/>, section "Configure autocommit frequency" | 2026-12-13 | "it is recommended to commit your changes manually, together with a commit message, using: `sudo etckeeper commit \"Reason for configuration change\"`" |
| VU3 | it-linux-host and it-backup-restore, Restore points: show etckeeper history | <https://ubuntu.com/server/docs/how-to/backups/install-etckeeper/>, section "Configure autocommit frequency" | 2026-12-13 | "The `vcs` etckeeper command provides access to any subcommand of the VCS... For example, in the case of git: `sudo etckeeper vcs log /etc/passwd`" |
| VU4 | it-linux-host, Observe: apt list --upgradable | <https://ubuntu.com/server/docs/tutorial/managing-software/>, section "Managing your software" | 2026-12-13 | "Run 'apt list --upgradable' to see them." |
| VU5 | it-linux-host, Observe and Verify: systemctl status and journalctl | <https://ubuntu.com/os/docs/latest/how-to/system-management/system-services/manage-units-with-systemctl/>, section "Manage services" | 2026-12-13 | "`systemctl status <unit>` | Shows status, recent logs, and active state info |" |
| VU6 | it-linux-host, Observe: netplan status and resolvectl | <https://ubuntu.com/server/docs/explanation/networking/configuring-networks/>, section "Identify Ethernet interfaces" | 2026-12-13 | "Or call Netplan to get a higher level overview of your network interfaces... `sudo netplan status -a`" |
| VU7 | it-linux-host, Observe: release identification via os-release | <https://manpages.ubuntu.com/manpages/resolute/man5/os-release.5.html>, section "DESCRIPTION" | 2026-12-13 | "The /etc/os-release and /usr/lib/os-release files contain operating system identification data." |
| VU9 | it-linux-host, Observe and Verify: df -h shows disk space | <https://manpages.ubuntu.com/manpages/resolute/man1/df.1.html>, section "DESCRIPTION" | 2026-12-13 | "df displays the amount of space available on the file system containing each file name argument." |
| VU10 | it-linux-host and it-backup-restore, Restore points: LVM snapshot stores only changed blocks | <https://ubuntu.com/server/docs/how-to/storage/manage-logical-volumes/>, section "Create a snapshot" | 2026-12-13 | "To create a snapshot of the bar logical volume and name it `lv_snapshot`, run: `sudo lvcreate --snapshot --name lv_snapshot --size 5g foo/bar`" |
| VU12 | it-linux-host, Observe and Pitfalls: sshd -t validates before restart | <https://ubuntu.com/server/docs/how-to/security/openssh-server/>, section "Configure OpenSSH" | 2026-12-13 | "check the configuration after changing it and before restarting the server: `sudo sshd -t`" |
| VU13 | it-linux-host, T3: do-release-upgrade and reboot-required | <https://ubuntu.com/server/docs/how-to-upgrade-your-release>, section "How to upgrade your Ubuntu release" | 2026-12-13 | "We recommend upgrading the system using the `do-release-upgrade` command on Server edition and cloud images." |
| VU14 | it-linux-host, Observe: timedatectl status | <https://ubuntu.com/server/docs/how-to/networking/timedatectl-and-timesyncd/>, section "Check status of `timedatectl`" | 2026-12-13 | "The current status of time and time configuration via `timedatectl` and `timesyncd` can be checked with the `timedatectl status` command" |
| VU15 | it-linux-host, T2: ufw enable and allow SSH | <https://ubuntu.com/server/docs/how-to/security/firewalls/>, section "Enable or disable ufw" | 2026-12-13 | "To enable `ufw`, run the following command from a terminal prompt: `sudo ufw enable`" |
| VU16 | it-linux-host and it-backup-restore, Access: no read-only credential documented | <https://ubuntu.com/server/docs/how-to/security/openssh-server/> and <https://ubuntu.com/server/docs/how-to/security/firewalls/>, read in full | 2026-12-13 | **Paraphrase (absence):** the OpenSSH and firewall pages describe installing and configuring sshd and ufw, and name no read-only SSH account, restricted shell, or read-only sudo rule. This is a reading of what the pages leave out, not a statement on them. |

| VT26 | it-truenas, T3: delete a pool or dataset | <https://api.truenas.com/v25.10/api_methods_pool.dataset.delete.html>, section "pool.dataset.delete" | 2026-12-13 | "Delete dataset/zvol id." |
