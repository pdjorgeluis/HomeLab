# Grounds

**Abstract.** Each outside claim that this project relies on is listed here with its source page, the date it was read (2026-12-13) and a quoted sentence, and each statement about a Hermes command is listed with the `--help` text behind it. The page also holds a register of enforcement claims, which says for each thing stock Hermes might enforce whether the documentation supplies a quote or calls it a convention, and the searches behind every statement of the form "the documentation says nothing". The pages show what their authors wrote and nothing about how well this project works. Where a sentence could not be quoted whole, the row says "paraphrase" and names the section; a few rows are marked as this project's own reading.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Reading the rows

- **Accessed** is the day the page was read: 2026-12-13 (UTC).
- **Quote** is text that exists on the page, copied without the page's markup and with whitespace collapsed. A quote is never assembled from two sentences and no word in it is altered. Some quotes are a stretch from the middle of a sentence; they are exact, and the row's page and section lead you to the rest.
- The addresses used for Hermes, `https://hermes-agent.nousresearch.com/docs/...`, redirect (HTTP 301) to `https://hermesagent.com/docs/...`. The site has a bot check that answers some plain command-line downloads with a check page rather than the documentation. The pages were therefore read in a browser, whose rendered text was saved and searched for every quote after collapsing whitespace, and with a page-extraction tool.
- **Two renderings.** The extraction tool and the browser showed the Kanban and Profiles pages with a few words different ("profiles" in one, "agents" in the other, in the same sentence). Each quote below was checked against the browser's rendering of the live page. When a quote does not match for you, try the other word.
- A row establishes what its source says. It does not establish that the claim holds on your setup, or that this project's method works; for that see [ADOPTION.md](ADOPTION.md) section 2.
- **Commands.** The text of each Hermes command was read from its `--help`, run on 2026-12-13. Commands that list, create, change or delete were **not run**, because their listings would reveal the setup of whoever runs them and the others would change it. The section "Commands" says which were run.

To check a quote yourself, open the page in a browser and search it with the browser's find (Ctrl+F). Markup (a link, bold text, a table cell) can split a quote, so if the whole quote is not found, search its first words and then its last words. Pages change; a find that fails later may mean the page moved on rather than that the row was wrong.

Pages used, by row prefix: **KB** Kanban <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban> (and, for WL, Kanban worker lanes <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban-worker-lanes>); **PR** Profiles <https://hermes-agent.nousresearch.com/docs/user-guide/profiles>; **SE** Security <https://hermes-agent.nousresearch.com/docs/user-guide/security>; **SL** Skills <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>; **TS** Toolsets reference <https://hermes-agent.nousresearch.com/docs/reference/toolsets-reference>; **CF** Configuration <https://hermes-agent.nousresearch.com/docs/user-guide/configuration>; **GW** Git worktrees <https://hermes-agent.nousresearch.com/docs/user-guide/git-worktrees>.

## Hermes pages: Kanban

| ID | Quote | Page and section | Accessed | Used for |
|----|-------|------------------|----------|----------|
| KB1 | "that lets multiple named agents collaborate on work without fragile in-process subagent swarms." | Kanban page, section "Kanban — Multi-Agent Collaboration" | 2026-12-13 | ADOPTION 3: the board is a durable, shared task board |
| KB2 | "every handoff is a row anyone can read and write" | Kanban page, section "Kanban — Multi-Agent Collaboration" | 2026-12-13 | METHOD 2, PRIVACY: the board is readable by every agent that uses it |
| KB3 | "Workspace — the directory a worker operates in. Three kinds:" | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 10, GROUNDS: the card workspace kinds are three |
| KB4 | "Deleted when the task completes — scratch is ephemeral by design." | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 10, OPERATIONS 2: a scratch workspace is deleted |
| KB5 | "dir:<path> — an existing shared directory (Obsidian vault, mail ops dir, per-account folder). Must be an absolute path." | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 10, OPERATIONS 3h: the `dir:` workspace kind |
| KB6 | "The path is otherwise trusted — it's your box, your filesystem, the worker runs with your uid." | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 10: a `dir:` path is trusted, not fenced |
| KB7 | "worktree — a git worktree under .worktrees/<id>/ for coding tasks." | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 10: the `worktree` workspace kind |
| KB8 | "Worker-side git worktree add creates it, using --branch when provided." | Kanban page, section "Core concepts" | 2026-12-13 | OPERATIONS 3h: who creates a `worktree` workspace |
| KB9 | "Link — task_links row recording a parent → child dependency. The dispatcher promotes todo → ready when all parents are done." | Kanban page, section "Core concepts" | 2026-12-13 | METHOD 4, 10: a card waits for its parents |
| KB10 | "it is the context handoff channel from a completed card to a new one" | Kanban page, section "Handing context to follow-up cards (the parent link)" | 2026-12-13 | METHOD 4, 10: a parent link carries context |
| KB11 | "Completed cards are immutable history — their context flows forward through the parent link." | Kanban page, section "Handing context to follow-up cards (the parent link)" | 2026-12-13 | METHOD 4: a fix is a new card |
| KB13 | "For best results, pair it with an agent whose toolsets are restricted to board operations (kanban, gateway, memory) so the orchestrator literally cannot execute implementation tasks even if it tries." | Kanban page, section "How the orchestrator behaves" | 2026-12-13 | METHOD 10, OPERATIONS 3c: restricting the orchestrator's toolsets |
| KB14 | "worker agents don't fan out or route unrelated work, and orchestrator agents don't execute implementation work" | Kanban page, section "How workers interact with the board" | 2026-12-13 | METHOD 10: what Hermes's own roles do not do |
| KB14b | "the convention (encoded in the auto-injected kanban guidance)" | Kanban page, section "How workers interact with the board" | 2026-12-13 | METHOD 10: Hermes calls its own roles a convention |
| KB16 | "separate unrelated streams of work — one per project, repo, or domain" | Kanban page, section "Boards (multi-project)" | 2026-12-13 | ADOPTION 9, OPERATIONS 3a: a dedicated board |
| KB17 | "Workers spawned for a task see only their board's tasks" | Kanban page, section "Boards (multi-project)" | 2026-12-13 | ADOPTION 9, OPERATIONS 3a, PRIVACY: workers see only their board |
| KB18 | "is subscribed to its completion and block events by default" | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | OPERATIONS 3e: who is subscribed by default |
| KB18b | "a classic CLI, cron or scripted create is not" | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | OPERATIONS 3e: other creators are not subscribed |
| KB19 | "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." | Kanban page, section "Recommended handoff evidence" | 2026-12-13 | METHOD 9, PRIVACY: keep secrets out of hand-offs |
| KB21 | "Kanban is deliberately single-host." | Kanban page, section "Out of scope" | 2026-12-13 | ADOPTION 3, OPERATIONS 1: one machine |
| KB22 | "hermes -p planner tools enable kanban" | Kanban page, section "Enabling tools for a chat agent" | 2026-12-13 | ADOPTION 9, OPERATIONS 3c: the command for the board toolset |
| KB23 | "if the gateway is up, ready tasks get picked up on the next tick (60s by default)." | Kanban page, section "Gateway-embedded dispatcher (default)" | 2026-12-13 | ADOPTION 3, OPERATIONS 1, 3d: the dispatcher needs the gateway |
| KB24 | "Start the gateway (hosts the embedded dispatcher)" | Kanban page, section "Quick start" | 2026-12-13 | OPERATIONS 3d: starting the gateway |
| KB25 | "Dispatcher-spawned workers are still task-scoped for destructive lifecycle operations and cannot mutate unrelated tasks." | Kanban page, section "How workers interact with the board" | 2026-12-13 | METHOD 10: workers are task-scoped |
| KB26 | "(Orchestrators) restore a blocked task to its source phase (review or ready), or todo while a parent remains open." | Kanban page, section "How workers interact with the board" | 2026-12-13 | METHOD 10, OPERATIONS 3i: unblock is an orchestrator tool |
| KB29 | "needs_input/capability/transient (surface to a human)" | Kanban page, section "How workers interact with the board" | 2026-12-13 | OPERATIONS 3i: some blocks surface to a human |
| KB30 | "A subscription removes itself automatically once the task reaches done or archived" | Kanban page, section "Gateway notifications" | 2026-12-13 | OPERATIONS 3e: subscriptions clean up |
| KB31 | "The project directory is the board-level workspace default every new task inherits (git repo → preserved worktree, plain dir → preserved directory); each task can still override it at creation time." | Kanban page, section "Managing boards from the dashboard" | 2026-12-13 | METHOD 10, OPERATIONS 3a: a board's project directory sets the default workspace |
| KB32 | "Agents drive the board through a dedicated kanban_* toolset" | Kanban page, section "Two surfaces: the model talks through tools, you talk through the CLI" | 2026-12-13 | OPERATIONS 3h: how an orchestrator creates cards |
| KB33 | "Each platform has its own selection under platform_toolsets.<platform> in config.yaml; the toolset is also a checkbox in hermes tools and the dashboard." | Kanban page, section "Enabling tools for a chat agent" | 2026-12-13 | GROUNDS PP2: the toolset selection is stored in config.yaml per platform |
| KB36 | "Use delegate_task when the result belongs in the parent's own context, the work can end with the session" | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | ADOPTION 10: when Hermes's own subagents are the better choice |
| KB37 | "every worker is a full OS process with its own identity." | Kanban page, section "Kanban — Multi-Agent Collaboration" | 2026-12-13 | ADOPTION 3, 4: each card is a worker with its own identity |
| KB39 | "Tasks in ~/.hermes/kanban.db are agent-agnostic on purpose (that's the coordination primitive)." | Kanban page, section "Security model" | 2026-12-13 | PRIVACY: the dashboard shows every agent's tasks |
| WL2 | "For Hermes agent lanes, the dispatcher's _default_spawn runs hermes -p <assignee> chat -q <prompt>" | Kanban worker lanes page, section "2. A spawn mechanism" | 2026-12-13 | METHOD 10: how a card's worker is started |

## Hermes pages: Profiles

| ID | Quote | Page and section | Accessed | Used for |
|----|-------|------------------|----------|----------|
| PR1 | "An agent is a separate Hermes home directory. Each agent gets its own directory containing its own config.yaml, .env, SOUL.md, memories, sessions, skills, cron jobs, and state database." | Profiles page, section "What are agents?" | 2026-12-13 | METHOD 10, ADOPTION 4, 9: a profile has its own home, config and skills |
| PR2 | "A sandbox is what limits filesystem access. Agents are not sandboxes." | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | METHOD 10, ADOPTION 9: not a sandbox |
| PR3 | "On the default local terminal backend, the agent still has the same filesystem access as your user account. A separate agent does not stop it from accessing folders outside its own directory." | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | METHOD 10, OPERATIONS 3f, ADOPTION 9, PRIVACY: same filesystem access |
| PR4 | "A workspace or working directory is where terminal commands start. That is controlled separately by terminal.cwd." | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | METHOD 10: what a working directory is |
| PR5 | "SOUL.md can guide the model, but it does not enforce a workspace boundary." | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | METHOD 10, ROLES 2, OPERATIONS 3b: an instruction file guides, it does not enforce |
| PR6 | "Each agent has its own .env file." | Profiles page, section "Different bot tokens" | 2026-12-13 | OPERATIONS 3f, PRIVACY: each profile has its own environment file |
| PR7 | "It gets the current agent's API keys (bot tokens and allowlists left out) and model" | Profiles page, section "Blank agent" | 2026-12-13 | ADOPTION 9, OPERATIONS 3b: a blank profile gets the current profile's keys |
| PR8 | "Copies your current agent's config.yaml, .env, SOUL.md, skills, and the curated memory files" | Profiles page, section "Clone config only (--clone)" | 2026-12-13 | ADOPTION 9, OPERATIONS 3b: what `--clone` copies |
| PR9 | "The alias works with every hermes subcommand — it's just hermes -p <name> under the hood." | Profiles page, section "Command aliases" | 2026-12-13 | OPERATIONS 3c: `-p` targets a profile |
| PR11 | "so the orchestrator knows what it's good at" | Profiles page, section "Blank agent" | 2026-12-13 | ROLES 2, OPERATIONS 3b: describe each profile |
| PR12 | "If you want an agent to start in a specific project folder, set an explicit absolute terminal.cwd in that agent's config.yaml:" | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | METHOD 10: `terminal.cwd` sets where commands start |
| PR13 | "This stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data." | Profiles page, section "Deleting an agent" | 2026-12-13 | OPERATIONS 8: deleting a profile |

## Hermes pages: Security

| ID | Quote | Page and section | Accessed | Used for |
|----|-------|------------------|----------|----------|
| SE1 | "Before executing any command, Hermes checks it against a curated list of dangerous patterns. If a match is found, the user must explicitly approve it." | Security page, section "Dangerous Command Approval" | 2026-12-13 | METHOD 10: dangerous-command approval |
| SE2 | "If no response is given within the timeout, the command is denied by default (fail-closed)." | Security page, section "Approval Timeout" | 2026-12-13 | METHOD 10: an unanswered prompt is a denial |
| SE3 | "Setting approvals.mode: off disables all safety prompts." | Security page, section "Approval Modes" | 2026-12-13 | METHOD 10, ADOPTION 6b: approvals can be switched off; the key name `approvals.mode` |
| SE4 | "YOLO mode bypasses all dangerous command approval prompts for the current session." | Security page, section "YOLO Mode" | 2026-12-13 | METHOD 10: YOLO mode |
| SE5 | "dangerous command checks are skipped because the container itself is the security boundary." | Security page, section "What Triggers Approval" | 2026-12-13 | METHOD 10: container backends skip the check |
| SE6 | "approvals.deny is its user-editable counterpart: a list of glob patterns that block matching terminal commands unconditionally" | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | METHOD 10, ADOPTION 10: user-editable deny rules |
| SE7 | "Patterns are fnmatch globs (*, ?, [...]) matched case-insensitively against the whole command text and individual executable-command candidates." | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | GROUNDS PP3: deny patterns are globs |
| SE8 | "git push --force* matches git push --force origin main but not git push origin main." | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | METHOD 10: how a deny pattern matches a git command |
| SE10 | "Deny rules are a shell-command policy, not a complete shell interpreter or an OS capability sandbox." | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | METHOD 10: deny rules are a shell-command policy |
| SE11 | "For containment, use OS permissions and an isolated backend with appropriately restricted mounts, credentials, and network access." | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | METHOD 10, ADOPTION 10: containment |
| SE12 | "The terminal tool runs as the same OS user and can still cat or overwrite denied paths via shell commands." | Security page, section "Cron and other Hermes state" | 2026-12-13 | METHOD 10, PRIVACY: the terminal reaches what the user can reach |
| SE13 | "When set, write_file and patch may only target paths inside the listed directory prefix(es). Anything outside is hard-blocked — not routed through dangerous-command approval." | Security page, section "HERMES_WRITE_SAFE_ROOT (optional sandbox)" | 2026-12-13 | METHOD 10: the optional write sandbox for the file tools |
| SE14 | "A push to any other branch still runs, so cron jobs and woken turns keep pushing their work branches." | Security page, section "Remote repository writes with nobody present" | 2026-12-13 | METHOD 10: unattended pushes to other branches still run |
| SE15 | "git push to main or master (including HEAD:main, +main, :main and --delete main), git push --all and --mirror, past any git global options (git --git-dir=<repo>/.git push origin main)" | Security page, section "Remote repository writes with nobody present" | 2026-12-13 | METHOD 10: unattended pushes to main or master are refused |
| SE17 | "Context files (AGENTS.md, .cursorrules, SOUL.md) are scanned for prompt injection before being included in the system prompt." | Security page, section "Context File Injection Protection" | 2026-12-13 | METHOD 9: what Hermes scans for prompt injection |
| SE20 | "Both execute_code and terminal strip sensitive environment variables from child processes to prevent credential exfiltration by LLM-generated code." | Security page, section "Environment Variable Passthrough" | 2026-12-13 | OPERATIONS 3f: sensitive variables are stripped from child processes |
| SE21 | "Store secrets securely — keep API keys in ~/.hermes/.env with proper file permissions" | Security page, section "Gateway Deployment Checklist" | 2026-12-13 | OPERATIONS 3f, PRIVACY: protect the environment file |
| SE22 | "Like the rest of the approval config, changes take effect immediately" | Security page, section "User-Defined Deny Rules (approvals.deny)" | 2026-12-13 | GROUNDS PP2: approval settings take effect from config.yaml |

## Hermes pages: Skills

| ID | Quote | Page and section | Accessed | Used for |
|----|-------|------------------|----------|----------|
| SL1 | "All skills live in ~/.hermes/skills/" | Skills page, section "Skills System" | 2026-12-13 | INSTALL, OPERATIONS 3g, TARGETS, ADOPTION 9: where Hermes skills live |
| SL2 | "The agent can modify or delete any skill." | Skills page, section "Skills System" | 2026-12-13 | METHOD 10: a skill cannot enforce |
| SL3 | "The agent only loads the full skill content when it actually needs it." | Skills page, section "Progressive Disclosure" | 2026-12-13 | README: skills load on demand |

## Hermes pages: Toolsets, configuration, worktrees and worker lanes

| ID | Quote | Page and section | Accessed | Used for |
|----|-------|------------------|----------|----------|
| CF1 | "When using the Docker backend, docker_volumes lets you share host directories with the container. Each entry uses standard Docker -v syntax: host_path:container_path[:options]." | Configuration page, section "Docker Volume Mounts" | 2026-12-13 | METHOD 10: Docker volume mounts |
| CF2 | "JSON array of "host:container[:ro]" strings" | Configuration page, section "Environment variable overrides" | 2026-12-13 | METHOD 10: the environment form of the mount list |
| CF3 | "# :ro for read-only" | Configuration page, section "Docker Backend" | 2026-12-13 | METHOD 10: a mount can be read-only |
| GW2 | "Git worktrees are the safest way to give each agent its own checkout without duplicating the entire repository." | Git worktrees page, section "Git Worktrees" | 2026-12-13 | METHOD 5: worktrees give each agent its own checkout |
| TS1 | "Toolsets are named bundles of tools that control what the agent can do." | Toolsets reference page, section "Toolsets Reference" | 2026-12-13 | METHOD 10: toolsets |
| TS2 | "Every tool belongs to exactly one toolset." | Toolsets reference page, section "How Toolsets Work" | 2026-12-13 | METHOD 10: every tool belongs to exactly one toolset |
| TS3 | "Core — A single logical group of related tools (e.g., file bundles read_file, write_file, patch, search_files)" | Toolsets reference page, section "How Toolsets Work" | 2026-12-13 | METHOD 10: the file toolset |
| TS5 | "Read-only research + media generation. No file writes, no terminal, no code execution." | Toolsets reference page, section "Core Toolsets" | 2026-12-13 | METHOD 10: the `safe` toolset |

## Other tools' install locations (TARGETS)

These rows only say where other tools look for skills or instructions, so that the installer can put files there. No page listed in this section is about this project.

| ID | Quote | Page | Accessed | Used for |
|----|-------|------|----------|----------|
| OT1 | "Personal skills are available across all your projects." | <https://code.claude.com/docs/en/skills> | 2026-12-13 | TARGETS: Claude Code personal skills |
| OT1b | "~/.claude/skills/<skill-name>/SKILL.md" | <https://code.claude.com/docs/en/skills> | 2026-12-13 | TARGETS: Claude Code personal location |
| OT2 | "Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." | <https://learn.chatgpt.com/docs/agent-configuration/agents-md> | 2026-12-13 | TARGETS: Codex instruction file |
| OT3 | "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." | <https://opencode.ai/docs/instructions/> | 2026-12-13 | TARGETS: OpenCode instruction file |

## Paraphrase rows and this project's own readings

These rows rest on something that could not be quoted as one sentence, or on a reading of what a page does not say. They are marked so. A reading is never presented as a documented fact elsewhere on the page.

| ID | Used for | Source | Accessed | What the page says (paraphrase) or what this project read |
|----|----------|--------|----------|-----------------------------------------------------------|
| PP1 | METHOD 10 row 1: the three workspace kinds | Kanban page, section "Core concepts" (Workspace) and `hermes kanban create --help` (CM5) | 2026-12-13 | **Paraphrase.** The page names three kinds: scratch (the default), `dir:<path>` and `worktree` (with `worktree:<path>` to pin the path); the `--help` text lists `scratch \| worktree \| worktree:<path> \| dir:<path>`. This project treats those as the kinds that exist and runs none of them. |
| PP2 | METHOD 10 row 3 and 5: whether a profile's toolsets and approvals are its own | Profiles page, section "What are agents?" (PR1), Security page (SE6, SE22) and Kanban page (KB33) | 2026-12-13 | **This project's reading.** A profile has its own `config.yaml` (PR1); the approval settings, including `approvals.deny`, are shown as keys of `config.yaml` on the Security page; the toolset selection is stored per platform in `config.yaml` (KB33). So these settings are per profile. No sentence says "per profile" in so many words. Untested. |
| PP3 | METHOD 10 row 6: other git commands in a deny rule | Security page, section "User-Defined Deny Rules" (SE6, SE7, SE8) | 2026-12-13 | **This project's reading.** The page's example denies `git push --force*` and says that the patterns are globs matched against the command text. A pattern such as `git commit*` would be matched the same way. The page does not give that example. Untested. |
| PP4 | METHOD 10 rows 4, 5, 12 and OPERATIONS 3i: who may unblock, and what a card's worker does at a dangerous-command prompt | Kanban page, tool table (KB26) and sections "Delivery modes" and "Remote repository writes with nobody present" | 2026-12-13 | **Not established.** The tool table marks the unblock tool as an orchestrator tool and says nothing that limits it to a person. The Security page says every Kanban worker's `hermes chat -q` is treated as a request that is not the user's own, and that under `single_query_mode: deny` it refuses a listed set of remote writes (SE15 and the same section). No single sentence states what a dispatcher-spawned worker does for every dangerous command. This project makes no claim about it. |
| PP5 | METHOD 5: a worktree made with git, named in the card | Git worktrees page (GW2) and `git worktree add` run on a scratch repository (CM15) | 2026-12-13 | **Paraphrase and a run.** The Hermes page shows `git worktree add` from the main repository and says worktrees are "the safest way to give each agent its own checkout". A card naming such a path with `--workspace dir:<absolute path>` uses only parts that the pages document. No card was created. |
| AB1 | METHOD 10 row 8 and ADOPTION 11: the documentation does not describe a read-only profile or mode | The whole documentation set; see section "Absence searches" below | 2026-12-13 | **A search result, not a fact about Hermes.** No page in the sitemap describes making a profile, an agent or a worker read-only. Pages searched and patterns are listed below. A search by pattern can miss a page that uses other words. |

## Absence searches

D8 asks that a statement of the form "the documentation says nothing about X" be backed by a search of the whole set. This is that search.

- **Set.** The sitemap at <https://hermes-agent.nousresearch.com/docs/sitemap.xml> (redirects to <https://hermesagent.com/docs/sitemap.xml>) lists 441 English pages (alternates in other languages were left out). All 441 were fetched with a browser on 2026-12-13 and their rendered text saved; every search below ran over all of them. None returned an error; one, `user-guide/egress`, holds only a short index text.
- **Pages read in full for this page** (the ones whose sections the rows cite): `user-guide/features/kanban`, `user-guide/features/kanban-worker-lanes`, `user-guide/features/kanban-tutorial`, `user-guide/profiles`, `user-guide/security`, `user-guide/features/skills`, `user-guide/git-worktrees`, `reference/toolsets-reference`, `reference/tools-reference`, `reference/profile-commands`, `reference/cli-commands`, `user-guide/configuration`, `user-guide/checkpoints-and-rollback`, `user-guide/features/tools`, `user-guide/features/delegation`, `guides/work-with-skills`.
- **Patterns and results** (case-insensitive, over the 441 pages):

| Pattern | Pages that matched | Reading |
|---------|-------------------|---------|
| `read-only (profile\|agent\|mode\|toolset\|scout\|worker)` | 1: `user-guide/features/codex-app-server-runtime` (the line "Deny → command is rejected; Codex continues in read-only mode.", about that runtime's own mode) | No Hermes profile or worker mode |
| `(profile\|agent\|worker)s? (can\|may\|could) be (made )?read-only` | none | |
| `make (a \|the )?(profile\|agent) read-only` | none | |
| `deny git\|block git\|disable git\|git (commands\|subcommands) (can\|may) be (denied\|blocked\|disabled)` | 1: `reference/cli-commands`, a line about update exit codes ("blocks git pull"), unrelated | No page offers a git-specific switch; deny rules are shell patterns (SE6) |
| `per-(profile\|agent) (approval\|toolset)` | 1: `developer-guide/desktop-plugin-sdk`, a comment about a desktop display hint | |
| the word `read-only` anywhere | many pages (security, configuration, MCP, plugins, Docker and others) | Each use was a property of something else (a mount, a file, a tool annotation, a root file system); none makes a profile read-only. The nearest are SE13 (write sandbox for the file tools), CF1 to CF3 (a read-only Docker mount) and TS5 (the `safe` toolset) |

- **What the search does not show.** It cannot show that Hermes lacks a feature, only that the pages as saved do not describe one. Pages change; run the search again before you rely on the result.

## Enforcement claims

The register D8 asks for. Every claim that stock Hermes enforces something has a quote here or is labelled "convention". "Enforced" means the documentation says Hermes does it.

| Claim | Status | Quote or reason |
|-------|--------|-----------------|
| A card has a workspace of a chosen kind | **Documented offer**, not an enforcement | KB3, KB4, KB5, KB7; `--help` CM5 |
| A card's parent links order the cards and carry results | **Documented** | KB9, KB10, KB11; `--help` CM5, CM6 |
| A worker is limited to its own card and board | **Documented**, and limited to cards | KB17, KB25 |
| A profile has its own toolsets and its own approval settings | **Documented** for the toolset mechanism (TS1, TS2, CM9, CM10, KB33); per-profile placement is a reading (PP2) | |
| The orchestrator cannot execute implementation tasks | **Documented only if you restrict its toolsets**; otherwise "the convention" | KB13, KB14 |
| A profile can be made read-only | **Not documented** (AB1); a scout that changes nothing is a **convention: a document cannot enforce it** | The nearest controls are SE13, CF1 to CF3 and TS5, each with a stated limit (SE12) |
| A worker stays in its worktree or working directory | **Convention: a document cannot enforce it** | PR2, PR3, PR4, PR5, SE12 |
| Git commands can be denied | **Documented for shell commands by pattern**, with the page's own limit | SE6, SE8, SE10; other commands: reading PP3 |
| A builder never pushes | **Convention** unless a deny rule is added; Hermes refuses unattended pushes to main or master only | SE14, SE15 |
| Dangerous commands need approval | **Documented**, and can be switched off or skipped | SE1, SE2, SE3, SE4, SE5 |
| A verifier is independent of the builder | **Convention: a document cannot enforce it**; rule V6 compares two labels | |
| Two fix rounds at most | **Convention**; rule G5 reads a number the orchestrator writes | |
| The human is the one who answers an escalation | **Convention** (PP4) | KB26, KB29 |
| A charter, a skill or a card is obeyed | **Convention: a document cannot enforce it** | PR5, SL2 |

## Commands

Every statement this project makes about a Hermes command rests on the `--help` text below, read on 2026-12-13 from the installed Hermes Agent (the first words of `hermes --version` are `Hermes Agent v0.22.6`). The lines are copied from the real output. **Only `--help` and `--version` were run.** No command that lists, creates, changes or deletes anything was run, because each would show or change the setup of the person running it.

### CM1. `hermes --version`

Used for: the version this project was checked against.

```text
Hermes Agent v0.22.6
```

(The first words of the first line. The rest of the line is a build identifier and is not reproduced.)

### CM2. `hermes --help`

Used for: the `-p` option.

```text
    hermes -p <profile> <cmd>     Run any command against a named profile's
                                  home (also --profile) — e.g. hermes -p coder gateway stop
```

### CM3. `hermes profile --help` and `hermes profile delete --help`

Used for: that profiles are managed with this command; `list`, `use`, `create`, `delete`, `describe`, `show`.

```text
    list                List all profiles
    use                 Set sticky default profile
    create              Create a new profile
    delete              Delete a profile
    describe            Read or set a profile's description (used by the
                        kanban orchestrator)
    show                Show profile details
```

```text
usage: hermes profile delete [-h] [-y] profile_name

positional arguments:
  profile_name  Profile to delete

options:
  -h, --help    show this help message and exit
  -y, --yes     Skip confirmation prompt
```

### CM4. `hermes profile create --help`

Used for: `--clone`, `--no-skills`, `--description`, and which flags exist.

```text
usage: hermes profile create [-h] [--clone] [--clone-all]
                             [--clone-from SOURCE] [--clone-channels]
                             [--sync-imports] [--no-alias] [--no-skills]
                             [--description DESCRIPTION]
                             profile_name

positional arguments:
  profile_name          Profile name (lowercase, alphanumeric)

options:
  -h, --help            show this help message and exit
  --clone               Copy config.yaml, .env, SOUL.md, and skills from
                        active profile (messaging bot tokens/allowlists are
                        left behind; see --clone-channels)
  --clone-all           Full copy of active profile (all state, excluding per-
                        profile history and messaging channels)
  --clone-from SOURCE   Source profile to clone from; implies --clone unless
                        --clone-all is set
  --clone-channels      Also copy the source's messaging channels (bot tokens,
                        allowlists, platform sections). Two profiles holding
                        one bot token collide; refused when the source is
                        served by a live multiplexed gateway.
  --sync-imports        With --clone/--clone-from: also carry over the `hermes
                        import-agent` sync manifest so the new profile stays
                        registered against the same Claude Code / Codex trees
                        (`hermes -p <name> import-agent --sync`). Never syncs
                        config from the source profile.
  --no-alias            Skip wrapper script creation
  --no-skills           Create an empty profile with no bundled skills (opts
                        out of `hermes update` skill sync)
  --description DESCRIPTION
                        One- or two-sentence description of what this profile
                        is good at. Used by the kanban decomposer to route
                        tasks based on role instead of profile name alone.
                        Skip and add later via `hermes profile describe`.
```

### CM5. `hermes kanban create --help`

Used for: creating a card; `--parent`, `--workspace`, `--branch`, `--body-file`, `--assignee`, `--skill`.

```text
usage: hermes kanban create [-h] [--body BODY] [--body-file PATH]
                            [--assignee ASSIGNEE] [--parent PARENT]
                            [--workspace WORKSPACE] [--branch BRANCH]
                            [--project PROJECT] [--tenant TENANT]
                            [--priority PRIORITY] [--triage]
                            [--idempotency-key IDEMPOTENCY_KEY]
                            [--max-runtime MAX_RUNTIME]
                            [--created-by CREATED_BY] [--skill SKILLS]
                            [--max-retries N] [--model MODEL_OVERRIDE]
                            [--provider PROVIDER_OVERRIDE]
                            [--completion-contract CONTRACT] [--goal]
                            [--goal-max-turns N]
                            [--initial-status {blocked,running}] [--json]
                            title

...
  --body-file PATH      Read the opening post from a file ('-' = stdin), so
                        bodies with embedded newlines or flag-like lines
                        survive shell quoting. Mutually exclusive with --body.
  --assignee ASSIGNEE   Profile name to assign
  --parent PARENT       Parent task id (repeatable)
  --workspace WORKSPACE
                        scratch | worktree | worktree:<path> | dir:<path>
                        (default: scratch; an explicit 'scratch' also opts out
                        of a project-scoped board's project)
  --branch BRANCH       Branch name for worktree tasks, e.g. wt/t6-wire
  --project PROJECT     Link to a project (id or slug). Anchors the task's
...
  --skill SKILLS        Skill to force-load into the worker (repeatable). The
                        kanban lifecycle is already injected automatically.
                        Example: --skill translation --skill github-code-
                        review
```

### CM6. `hermes kanban link --help`

Used for: adding a dependency to cards that already exist.

```text
usage: hermes kanban link [-h] parent_id child_id

positional arguments:
  parent_id
  child_id

options:
  -h, --help  show this help message and exit
```

### CM7. `hermes kanban boards create --help`

Used for: the slug, `--name`, `--switch`, `--default-workdir`.

```text
usage: hermes kanban boards create [-h] [--name NAME]
                                   [--description DESCRIPTION] [--icon ICON]
                                   [--color COLOR] [--switch]
                                   [--default-workdir DEFAULT_WORKDIR]
                                   slug

positional arguments:
  slug                  Board slug (kebab-case, e.g. atm10-server)

options:
  -h, --help            show this help message and exit
  --name NAME           Human-readable display name (defaults to Title Case of
                        slug)
  --description DESCRIPTION
                        Optional description
  --icon ICON           Optional emoji or single-character icon for the
                        dashboard
  --color COLOR         Optional hex color (e.g. '#8b5cf6') for the dashboard
  --switch              Switch to the new board after creating it
  --default-workdir DEFAULT_WORKDIR
                        Default workspace path for tasks created on this board
```

### CM8. `hermes kanban --help`

Used for: what the board is; the verbs; the `--board` option; `show`, `block`, `unblock`, `notify-subscribe`.

```text
Durable SQLite-backed task board shared across Hermes profiles. Tasks are
```

and from the list of verbs:

```text
    create              Create a new task
    list (ls)           List tasks
    show                Show a task with comments + events
    link                Add a parent->child dependency
    comment             Append a comment
    block               Mark one or more tasks blocked
    unblock             Return blocked/scheduled tasks to ready, or todo while
                        parents remain open
    stats               Per-status + per-assignee counts + oldest-ready age
    notify-subscribe    Subscribe a gateway source to a task's terminal events
                        (used by /kanban subscribe in the gateway adapter)
    assignees           List known profiles + per-profile task counts (union
                        of ~/.hermes/profiles/ and current assignees on the
                        board)
```

and the option:

```text
  --board <slug>        Board slug to operate on. Defaults to the current
                        board (set via `hermes kanban boards switch <slug>` or
                        the HERMES_KANBAN_BOARD env var). Use `hermes kanban
                        boards list` to see all boards.
```

### CM9. `hermes tools enable --help`

Used for: enabling the board toolset for the orchestrator.

```text
usage: hermes tools enable [-h] [--platform PLATFORM] NAME [NAME ...]

positional arguments:
  NAME                 Toolset name or MCP tool in server:tool form

options:
  -h, --help           show this help message and exit
  --platform PLATFORM  Platform to apply to (default: cli)
```

### CM10. `hermes tools disable --help`

Used for: that a toolset can be disabled for a platform.

```text
usage: hermes tools disable [-h] [--platform PLATFORM] NAME [NAME ...]

positional arguments:
  NAME                 Toolset name (e.g. web) or MCP tool in server:tool form

options:
  -h, --help           show this help message and exit
  --platform PLATFORM  Platform to apply to (default: cli)
```

### CM11. `hermes tools --help` and `hermes tools list --help`

Used for: the read-only listing of a profile's tools.

```text
usage: hermes tools [-h] [--summary] {list,disable,enable,post-setup} ...

Enable, disable, or list tools for CLI, Telegram, Discord, etc. Built-in
toolsets use plain names (e.g. web, memory). MCP tools use server:tool
notation (e.g. github:create_issue). Run 'hermes tools' with no subcommand for
the interactive configuration UI.

positional arguments:
  {list,disable,enable,post-setup}
    list                Show all tools and their enabled/disabled status
    disable             Disable toolsets or MCP tools
    enable              Enable toolsets or MCP tools
    post-setup          Run a provider's post-setup install hook
                        (npm/pip/binary)

options:
  -h, --help            show this help message and exit
  --summary             Print a summary of enabled tools per platform and exit
usage: hermes tools list [-h] [--platform PLATFORM]

options:
  -h, --help           show this help message and exit
  --platform PLATFORM  Platform to show (default: cli)
```

### CM12. `hermes kanban notify-subscribe --help`

Used for: subscribing a chat to a card.

```text
usage: hermes kanban notify-subscribe [-h] --platform PLATFORM
                                      --chat-id CHAT_ID
                                      [--thread-id THREAD_ID]
                                      [--user-id USER_ID]
                                      [--user-id-alt USER_ID_ALT]
                                      [--chat-type {dm,group,channel,thread}]
                                      [--parent-chat-id PARENT_CHAT_ID]
                                      [--guild-id GUILD_ID]
                                      [--notifier-profile NOTIFIER_PROFILE]
                                      [--delivery-mode {notify,notify+wake,wake}]
                                      task_id

...
  --delivery-mode {notify,notify+wake,wake}
                        How the kanban-notifier reacts to terminal events for
                        this subscription: 'notify' (passive message only;
                        default), 'notify+wake' (message AND wake the
                        destination gateway agent so it reads the full board
```

### CM13. `hermes gateway status --help` and `hermes gateway start --help`

Used for: whether a gateway runs; starting it.

```text
usage: hermes gateway status [-h] [--deep] [-l] [--system]
usage: hermes gateway start [-h] [--system] [--all] [--force]
  --force     Start a separate gateway for this profile even when the default
              multiplexer already serves it (not recommended: two pollers on
              one bot token, port conflicts)
```

### CM14. `hermes kanban show --help`, `comment --help`, `unblock --help`, `block --help`

Used for: reading a card; how a card stops and how it goes on.

```text
usage: hermes kanban show [-h] [--json] [--state-type {status,outcome}]
                          [--state-name VALUE]
                          task_id
usage: hermes kanban comment [-h] [--author AUTHOR] [--max-len MAX_LEN]
                             task_id text [text ...]
usage: hermes kanban unblock [-h] [--reason REASON] task_ids [task_ids ...]
  --reason REASON  Optional reason/note — recorded as a comment before
                   unblocking. Quote multi-word reasons.
usage: hermes kanban block [-h] [--ids IDS [IDS ...]]
                           [--kind {capability,dependency,needs_input,transient}]
                           task_id [reason ...]
  --kind {capability,dependency,needs_input,transient}
                        Typed block reason. 'dependency' waits in todo (auto-
                        promoted when parents finish, no human);
                        'needs_input'/'capability' go to blocked for a human;
                        'transient' marks a maybe-flaky failure. Repeated
                        same-kind re-blocks after unblock route the task to
```

### CM15. `git` commands, run on a scratch repository

Not Hermes commands. Run on 2026-12-13 in a new temporary folder (shown as `<scratch>`), to show the read-only commands in ADOPTION 6b and the worktree commands in METHOD 5 and OPERATIONS 3h:

```text
$ git --version
git version 2.56.0
$ git rev-parse --is-inside-work-tree
true
$ git status --short
(no output)
$ git worktree add -b slice/demo ../wt-demo
Preparing worktree (new branch 'slice/demo')
HEAD is now at 2f8e29b start
$ git worktree list
<scratch>/repo    2f8e29b [main]
<scratch>/wt-demo 2f8e29b [slice/demo]
$ git worktree remove ../wt-demo
(rc=0; `git worktree list` then shows only <scratch>/repo)
```

### CM16. `hermes kanban boards --help`, `boards list --help`, `boards rm --help`

Used for: boards as isolated queues; the listing; undoing a board.

```text
Boards let you separate unrelated streams of work (projects, repos, domains)
    list (ls)           List all boards with task counts
    rm (remove, delete)
                        Archive (default) or delete a board
usage: hermes kanban boards list [-h] [--json] [--all]
usage: hermes kanban boards rm [-h] [--delete] slug
  --delete    Hard-delete the board directory instead of archiving it. Default
```

### CM17. The read-only commands of the decision table

Used for: ADOPTION 6b. Only their `--help` lines were read.

```text
usage: hermes profile list [-h]
usage: hermes kanban list [-h] [--mine] [--assignee ASSIGNEE]
                          [--status {archived,blocked,done,ready,review,running,scheduled,todo,triage}]
                          [--tenant TENANT] [--session SESSION] [--archived]
                          [--json]
                          [--sort {assignee,completed-desc,created,created-desc,priority,priority-desc,status,title,updated}]
usage: hermes kanban stats [-h] [--json]
usage: hermes kanban assignees [-h] [--json]
usage: hermes skills list [-h] [--source {all,hub,builtin,local}]
                          [--enabled-only]
  --enabled-only        Hide disabled skills. Use with -p <profile> to see
                        exactly which skills will load for that profile.
usage: hermes config get [-h] [--json] [--raw] [key]
  --raw       Print credential values unmasked (default masks
              api_key/token/secret-shaped values)
```

and, from `hermes config --help`, the line that says what `show` does (ADOPTION tells readers not to use it):

```text
    show                Show current configuration
```

### CM18. `git` commands shown in the craft skills, run on a scratch repository

Not Hermes commands. Every git command that a craft skill (`code-recon`, `code-build`, `code-rootcause`, `code-refactor`, `code-worktree`, `code-verdict`, `code-probe`) shows was run on 2026-12-14, with git 2.56.0, in a new temporary folder (shown as `<scratch>`) holding a repository of six small files whose history is: `start`, `docs: notes`, `perf: use integer division` (this commit makes one test fail), then two more `docs:` commits. Placeholders in the skills (`<base commit>`, `<path>`) stand for what is shown here as `572742d` and the paths of this repository. Lines marked `[...]` were left out of this excerpt; every other line is the real output, except that the real folder name is replaced by `<scratch>` (so the column padding of `git worktree list` differs) and the parenthesised notes are added.

```text
$ git ls-files
.gitignore
NOTES.md
src/__init__.py
src/avg.py
tests/__init__.py
tests/test_avg.py
$ git grep -n 'def average'
src/avg.py:1:def average(values):
$ git log --oneline -n 3
e988cba docs: even more notes
7342a12 docs: more notes
ae4d662 perf: use integer division
$ git log --oneline -n 3 -- src/avg.py
ae4d662 perf: use integer division
572742d start
$ git log --oneline -n 5 -- src/avg.py
ae4d662 perf: use integer division
572742d start
$ git grep -n 'average' -- tests
tests/test_avg.py:2:from src.avg import average
tests/test_avg.py:7:        self.assertEqual(average([1, 2, 3]), 2)
tests/test_avg.py:10:        self.assertEqual(average([1, 2]), 1.5)
$ git diff 572742d..HEAD
diff --git a/NOTES.md b/NOTES.md
[...]
diff --git a/src/avg.py b/src/avg.py
[...]
-    return sum(values) / len(values)
+    return sum(values) // len(values)
$ git worktree add -b slice/demo-two ../wt-two 572742d
Preparing worktree (new branch 'slice/demo-two')
HEAD is now at 572742d start
$ git worktree list
<scratch>/repo   e988cba [main]
<scratch>/wt-two 572742d [slice/demo-two]
$ git branch --show-current          (run inside wt-two)
slice/demo-two
$ git status --short                 (after creating src/extra.py)
?? src/extra.py
$ git add src/extra.py
(no output)
$ git commit -m 'feat: add extra module'
[slice/demo-two ab9e96f] feat: add extra module
 1 file changed, 1 insertion(+)
 create mode 100644 src/extra.py
$ git rev-parse --short HEAD
ab9e96f
$ git log --oneline 572742d..HEAD
ab9e96f feat: add extra module
$ git diff --name-only 572742d..HEAD
src/extra.py
$ git diff --stat 572742d..HEAD
 src/extra.py | 1 +
 1 file changed, 1 insertion(+)
$ git diff --exit-code 572742d -- tests      (rc=0, no output: no test changed)
$ git diff --exit-code 572742d -- tests      (after appending a line to tests/test_avg.py; rc=1)
diff --git a/tests/test_avg.py b/tests/test_avg.py
[...]
+# changed
$ git switch main                            (run inside wt-two; rc=128)
fatal: 'main' is already used by worktree at '<scratch>/repo'
$ git revert --no-edit HEAD
[slice/demo-two d8462bb] Revert "feat: add extra module"
 1 file changed, 1 deletion(-)
 delete mode 100644 src/extra.py
$ git log --oneline 572742d..HEAD
d8462bb Revert "feat: add extra module"
ab9e96f feat: add extra module
$ git status --short                         (after appending a line to src/avg.py)
 M src/avg.py
$ git restore src/avg.py
(no output; `git status --short` then prints nothing)
$ git worktree add -b scratch/bisect ../wt-bisect main
Preparing worktree (new branch 'scratch/bisect')
HEAD is now at e988cba docs: even more notes
$ python3 -B -m unittest discover -s tests -t . 2>&1 | tail -3     (inside wt-bisect)
Ran 2 tests in 0.001s

FAILED (failures=1)
$ git bisect start
status: waiting for both 'good' and 'bad' commits
$ git bisect bad
status: waiting for 'good' commit(s), 'bad' commit known
$ git bisect good 572742d
Bisecting: 1 revision left to test after this (roughly 1 step)
[ae4d662793a7a9a590ff65306a3f78aa0d310c56] perf: use integer division
$ git bisect run python3 -B -m unittest discover -s tests -t .
running 'python3' '-B' '-m' 'unittest' 'discover' '-s' 'tests' '-t' '.'
[... the failing test's report ...]
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[3b4f170bee9d615aa4d3f520ed915fd2452e0d9e] docs: notes
running 'python3' '-B' '-m' 'unittest' 'discover' '-s' 'tests' '-t' '.'
[... a passing run ...]
ae4d662793a7a9a590ff65306a3f78aa0d310c56 is the first 'bad' commit
[... the commit's header and diffstat ...]
bisect found first 'bad' commit
$ git bisect reset
Previous HEAD position was 3b4f170 docs: notes
Switched to branch 'scratch/bisect'
$ git bisect start main 572742d       (in a second throwaway worktree)
Bisecting: 1 revision left to test after this (roughly 1 step)
[ae4d662793a7a9a590ff65306a3f78aa0d310c56] perf: use integer division
$ git bisect run sh ../skip.sh        (a script that exits 125 for the commit "perf: use integer division")
running 'sh' '../skip.sh'
[...]
There are only 'skip'ped commits left to test.
The first 'bad' commit could be any of:
[... two commit ids ...]
We cannot bisect more!
error: bisect run cannot continue any more
$ git worktree remove ../wt-two             (a modified or untracked file was in it; rc=128)
fatal: '../wt-two' contains modified or untracked files, use --force to delete it
$ git worktree remove ../wt-two             (after the file was deleted by hand; rc=0, no output)
$ git worktree list
<scratch>/repo e988cba [main]
$ git branch --list 'slice/*'               (after the worktree was removed)
  slice/demo-two
```

What this shows, and no more: the skills' git commands work as written on a repository of this shape with this git version; git refuses to check out a branch that another worktree holds; `git worktree remove` refuses a worktree with modified or untracked files and leaves the branch in place; `git bisect run` finds the first commit that fails; exit status 125 makes it skip. The behaviour of other git versions was not tested. The skills also name, without showing them, git operations that they forbid (amending, rebasing, resetting away commits, forcing, pushing, merging, tagging); none of them was run.

### CM19. `hermes kanban edit --help`

Used for: OPERATIONS section 3 (the note on `--skill`): the options of `edit` name no skills option. Read only; `edit` itself was not run.

```text
$ hermes kanban edit --help
usage: hermes kanban edit [-h] [--title TITLE] [--body BODY]
                          [--priority PRIORITY] [--result RESULT]
                          [--summary SUMMARY] [--metadata METADATA]
                          task_id

positional arguments:
  task_id

options:
  -h, --help           show this help message and exit
  --title TITLE        Replace the task title
  --body BODY          Replace the task body
  --priority PRIORITY  Replace the task priority
  --result RESULT      Backfilled task result text for a done task
  --summary SUMMARY    Structured handoff summary. Falls back to --result if
                       omitted.
  --metadata METADATA  JSON dict of structured facts to store on the latest
                       completed run.
```

### Which commands were run

| Command | Run? |
|---------|------|
| `hermes --version`, and every `--help` above | Yes |
| `git --version`, `git rev-parse`, `git status --short`, `git worktree add`, `git worktree list`, `git worktree remove` | Yes, on a scratch repository (CM15) |
| `git ls-files`, `git grep -n`, `git log --oneline`, `git branch --show-current`, `git add`, `git commit -m`, `git diff` (plain, `--name-only`, `--stat`, `--exit-code`), `git switch`, `git revert --no-edit`, `git restore`, `git bisect` (start, bad, good, run, reset), `git branch --list` | Yes, on a scratch repository (CM18) |
| `python3 -I -B tools/code-team/codecheck.py ...` and `install.py ...` | Yes; the real output is in [OPERATIONS.md](OPERATIONS.md) and [INSTALL.md](INSTALL.md) |
| every other command in the decision table (`hermes profile list`, `hermes kanban boards list`, `hermes kanban assignees`, `hermes kanban stats`, `hermes kanban list --status done`, `hermes kanban show <card-id>`, `hermes gateway status`, `hermes skills list`, `hermes -p <profile> tools list`, `hermes config get approvals.mode`) | **No.** They only read, but they print the setup of the person who runs them; only their `--help` text was read |

### Not run, and why

- The commands that create, change or delete: `hermes profile create`, `hermes profile delete`, `hermes kanban boards create`, `hermes kanban boards rm`, `hermes kanban create`, `hermes kanban link`, `hermes kanban block`, `hermes kanban unblock`, `hermes kanban comment`, `hermes kanban notify-subscribe`, `hermes tools enable`, `hermes tools disable`, `hermes gateway start`. Their flags come from `--help` only. No card, board, profile, subscription or setting was created or changed while writing this page.
- `hermes config get approvals.mode`: the key name comes from the Security page (SE3), not from running the command. If the key is not set in your configuration, the command may print nothing or an error: write "not set".
- `hermes -p <profile> ...`: used with commands above; `-p` was read from CM2 and from the Profiles page (PR9).
- Tried only in the two small runs described in [ADOPTION.md](ADOPTION.md) (a bug lane on a live board, workers on `dir:` cards chained by `--parent`; the `worktree` kind was not used): the shapes in OPERATIONS section 3. Everything else below is untested.
- Untested, by design: a card of workspace kind `worktree`; a live board with a fix round or an ESCALATE; the copying of a skill folder into a named profile's skills folder; whether a variable from a profile's environment file reaches a worker's terminal commands; whether a deny rule in a profile's `config.yaml` applies to a card's worker; what a dispatcher-spawned worker does at a dangerous-command prompt (PP4).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
