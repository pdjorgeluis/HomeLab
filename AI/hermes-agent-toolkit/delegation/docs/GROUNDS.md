# Grounds

**Abstract.** This page lists every outside claim the project relies on, with the page it comes from, the date the page was read (2026-12-13) and a sentence quoted from it, and every statement about a Hermes command with the command that was run and its first lines. What the pages establish is what their authors wrote; none of them measures this project. Where a needed sentence could not be quoted, the row says "paraphrase" and names the page section instead.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-13 (UTC).
- **Quote** is a sentence that exists on the page, copied with the page's markup removed. Where the page's text breaks across lines, the quote is joined into one line.
- The Hermes documentation addresses used here, `https://hermes-agent.nousresearch.com/docs/...`, redirect (HTTP 301) to `https://hermesagent.com/docs/...`. That site sits behind a bot check: a plain command-line download of either address was answered with a bot-check page (HTTP 403, titled "Vercel Security Checkpoint") at the time of checking, and only sometimes with the documentation, so the Hermes quotes were checked by reading the pages with a browser-capable fetch tool.
- A row proves what the source says. It does not prove the claim is true of your setup, and it does not prove this project's method works. For that, see [ADOPTION.md](ADOPTION.md) C7.

To check a quote yourself, use the part that matches the row.

**(a) Anthropic rows X1-X8.** These pages answer a plain download. Run this, with the page address and the quote in the two quoted places:

```bash
curl -sL "<URL>" | python3 -I -B -c 'import sys,re,html
t=re.sub(r"<(script|style)[^>]*>.*?</\1>"," ",sys.stdin.read(),flags=re.S|re.I)
t=html.unescape(re.sub(r"<[^>]*>","",t)).translate({0x2018:39,0x2019:39,0x201c:34,0x201d:34})
f=lambda s:" ".join(s.split())
print(f(t).count(f(sys.argv[1])))' "<quote>"
```

The pipeline removes the markup, turns HTML entities (such as `&#x27;`) into characters, makes typographic apostrophes and quotation marks plain, and collapses all whitespace, then counts the quote. It prints 1 or more when the quote is on the page, and 0 when it is not. Run on 2026-12-13:

```text
X1 (building-effective-agents, "we recommend finding the simplest solution possible, ...")  -> 1
X3 (multi-agent-research-system, "agents typically use about 4× more tokens than chat interactions, ...")  -> 1
a sentence that is not on the page  -> 0
```

**(b) Hermes rows H and P.** Do not rely on a command-line download: the bot check can answer it with a "Vercel Security Checkpoint" page, and then every count is 0. Open the page in a browser and use the browser's find (Ctrl+F) for the quote. A quote may be split across lines or by markup (a link, bold text, a table cell), so if the whole quote is not found, search for its first few words, then for its last few words.

The pages change; a 0 or a failed find later means the page changed, not necessarily that the row was wrong.

## Hermes pages

Kanban page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban>. Profiles page: <https://hermes-agent.nousresearch.com/docs/user-guide/profiles>.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| H1 | CONTRACT, intro: what the board is | Kanban page, opening paragraph | 2026-12-13 | "Hermes Kanban is a durable task board, shared across all your Hermes agents, that lets multiple named agents collaborate on work without fragile in-process subagent swarms." |
| H2 | CONTRACT A1: the coordinator does not do worker work | Kanban page, section "How workers interact with the board" | 2026-12-13 | "the convention (encoded in the auto-injected kanban guidance) is that worker agents don't fan out or route unrelated work, and orchestrator agents don't execute implementation work." |
| H3 | TEAMS B3: a chain is enforced by the board | Kanban page, section "Core concepts" | 2026-12-13 | "The dispatcher promotes todo → ready when all parents are done." |
| H4 | ADOPTION C3: when a board helps | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | "Use Kanban when work crosses agent boundaries, needs to survive restarts, might need human input, might be picked up by a different role, or needs to be discoverable after the fact." |
| H6 | ADOPTION C6: start on a scratch board | Kanban page, section "Boards (multi-project)" | 2026-12-13 | "Boards let you separate unrelated streams of work — one per project, repo, or domain — into isolated queues." |
| H7 | CONTRACT A7: subscriptions clean up | Kanban page, section "Gateway notifications" | 2026-12-13 | "A subscription removes itself automatically once the task reaches done or archived; no cleanup needed." |
| H8 | CONTRACT A7: who is subscribed by default | Kanban page, section "Kanban vs. delegate_task" (table row "Parent") | 2026-12-13 | "A gateway, TUI or Desktop chat that creates a task is subscribed to its completion and block events by default; a classic CLI, cron or scripted create is not" |
| H9 | CONTRACT A3: a scratch workspace is deleted | Kanban page, section "Core concepts" (Workspace) | 2026-12-13 | "Deleted when the task completes — scratch is ephemeral by design." |
| H10 | TEAMS B3: the chain shape exists on the board | Kanban page, section "Collaboration patterns" | 2026-12-13 | "role chain: scout → editor → writer" |
| H11 | TEAMS B4: a fix is a new card | Kanban page, section "Handing context to follow-up cards" | 2026-12-13 | "Completed cards are immutable history — their context flows forward through the parent link." |
| H12 | ADOPTION C2: hand-off latency | Kanban page, section "Core concepts" (Dispatcher) | 2026-12-13 | "a long-lived loop that, every N seconds (default 60)" |
| H13 | README: this project is not `delegate_task` | Kanban page, section "Kanban vs. delegate_task" | 2026-12-13 | "Use delegate_task when the result belongs in the parent's own context, the work can end with the session, and no other agent or person needs to pick it up." |
| H14 | TEAMS B3: an earlier card hands context on | Kanban page, section "Handing context to follow-up cards" | 2026-12-13 | "A parent link is not just a scheduling gate — it is the context handoff channel from a completed card to a new one." |
| H15 | ADOPTION C1: a board needs a running gateway | Kanban page, section "Gateway-embedded dispatcher (default)" | 2026-12-13 | "Without a running gateway, ready tasks stay where they are until one comes up" |
| H16 | ADOPTION C1: one machine | Kanban page, section "Out of scope" | 2026-12-13 | "Kanban is deliberately single-host." |
| H17 | ADOPTION C5: the coordinator needs the board tools | Kanban page, section "Enabling tools for a chat agent" | 2026-12-13 | "Enable the kanban toolset for the agent and platform that should orchestrate work:" |
| H18 | PRIVACY: a board is readable by every agent that uses it | Kanban page, opening paragraph | 2026-12-13 | "every handoff is a row anyone can read and write" |
| H19 | PRIVACY: keep secrets out of handoffs | Kanban page, section "Recommended handoff evidence" | 2026-12-13 | "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." |
| P1 | README: profile and agent mean the same thing | Profiles page, section "Agents, running agents, and bots" | 2026-12-13 | "Agents were called profiles before, which is why the CLI manages them with hermes profile." |
| P2 | ADOPTION C6: one profile per agent | Profiles page, opening section | 2026-12-13 | "Never point two agent processes at the same Hermes home." |
| P3 | ADOPTION C6: no isolation is added | Profiles page, section "Agents vs workspaces vs sandboxing" | 2026-12-13 | "A sandbox is what limits filesystem access. Agents are not sandboxes." |
| P4 | ADOPTION C5: describe a worker's role | Profiles page, section "Creating an agent" | 2026-12-13 | "so the orchestrator knows what it's good at" |

(There is no H5; the ids were not renumbered. H-rows quote the Kanban page; P-rows quote the Profiles page.)

## Paraphrase rows

These rows rest on a sentence that could not be quoted here, so they are marked paraphrase and point to the section.

| ID | Used for | Source | Accessed | What the page says (paraphrase) |
|----|----------|--------|----------|---------------------------------|
| PP1 | README: how Hermes's own `delegate_task` differs from the board | Kanban page, section "Kanban vs. delegate_task", subsection "One-sentence distinction" | 2026-12-13 | `delegate_task` runs helper agents inside one conversation and returns their summaries to it; the board is a work queue in which every handoff is a row that any agent or person can read. This project is about the second. |

## Anthropic pages

Building effective agents: <https://www.anthropic.com/research/building-effective-agents>. How a multi-agent research system was built: <https://www.anthropic.com/engineering/multi-agent-research-system>. Both describe Anthropic's own systems, not this project.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| X1 | ADOPTION C2: prefer the simplest thing | Building effective agents, introduction | 2026-12-13 | "we recommend finding the simplest solution possible, and only increasing complexity when needed" |
| X2 | ADOPTION C2: the cost of agentic systems | Building effective agents, introduction | 2026-12-13 | "Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense." |
| X3 | ADOPTION C2: token cost | How a multi-agent research system was built, section on token use | 2026-12-13 | "agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats" |
| X4 | ADOPTION C2: economics | How a multi-agent research system was built, same section | 2026-12-13 | "require tasks where the value of the task is high enough to pay for the increased performance" |
| X5 | ADOPTION C2: coordination | How a multi-agent research system was built | 2026-12-13 | "Multi-agent systems have key differences from single-agent systems, including a rapid growth in coordination complexity." |
| X6 | TEAMS B2: one agent produces, another evaluates | Building effective agents, workflow "Evaluator-optimizer" | 2026-12-13 | "one LLM call generates a response while another provides evaluation and feedback in a loop" |
| X7 | TEAMS B2: why acceptance has expected output | Building effective agents, workflow "Evaluator-optimizer" | 2026-12-13 | "when we have clear evaluation criteria" |
| X8 | ADOPTION C5: add steps only if they earn it | Building effective agents, closing section | 2026-12-13 | "you should consider adding complexity only when it demonstrably improves outcomes" |

What these establish: Anthropic recommends starting simple and adding structure only when it pays; its own multi-agent system used far more tokens than a chat; and an evaluator works best with clear criteria. What they do not establish: that this project's cards, lanes or gate improve results, or what they cost in your setup.

## Install locations (TARGETS)

Only the install locations of other tools, read to say where the installer's files go. None of these pages describes this project.

| ID | Used for | Source | Accessed | Quote |
|----|----------|--------|----------|-------|
| T1 | TARGETS, Hermes: where skills live | <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>, opening section | 2026-12-13 | "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." |
| T2 | TARGETS, Claude Code: personal skills | <https://code.claude.com/docs/en/skills>, section on creating a skill | 2026-12-13 | "Personal skills are available across all your projects." |
| T3 | TARGETS, Codex: the home instruction file | <https://learn.chatgpt.com/docs/agent-configuration/agents-md>, section "Global scope" | 2026-12-13 | "In your Codex home directory (defaults to ~/.codex, unless you set CODEX_HOME), Codex reads AGENTS.override.md if it exists. Otherwise, Codex reads AGENTS.md." |
| T4 | TARGETS, OpenCode: the global instruction file | <https://opencode.ai/docs/instructions/>, section on placing AGENTS.md | 2026-12-13 | "OpenCode loads the global file followed by every AGENTS.md from the current workspace directory toward the home directory." |

## Commands

Every statement this project makes about a Hermes command was checked by running the command on 2026-12-13, against Hermes Agent v0.22.6 (the first line of `hermes --version`). The lines below are copied from the real output. Where the first line of an output is a usage line that lists every subcommand, it is not reproduced; the description lines that follow it are.

### C1. `hermes kanban --help`

Used for: what the board is; the verbs a person can use; `context` and `notify-subscribe`.

```text
Durable SQLite-backed task board shared across Hermes profiles. Tasks are
claimed atomically, can depend on other tasks, and are executed by a named
profile in an isolated workspace. See https://hermes-
agent.nousresearch.com/docs/user-guide/features/kanban.
```

and, from the list of verbs further down the same output:

```text
    create              Create a new task
    list (ls)           List tasks
    show                Show a task with comments + events
    context             Print the full context a worker sees for a task (title
                        + body + parent results + comments).
    notify-subscribe    Subscribe a gateway source to a task's terminal events
                        (used by /kanban subscribe in the gateway adapter)
```

### C2. `hermes kanban create --help`

Used for: the flags in the commands shown in CONTRACT and TEAMS.

```text
usage: hermes kanban create [-h] [--body BODY] [--body-file PATH]
                            [--assignee ASSIGNEE] [--parent PARENT]
                            [--workspace WORKSPACE] [--branch BRANCH]
```

and the option lines:

```text
  --body-file PATH      Read the opening post from a file ('-' = stdin), so
  --assignee ASSIGNEE   Profile name to assign
  --parent PARENT       Parent task id (repeatable)
```

### C3. `hermes profile --help`

Used for: that profiles are managed with this command; `list`, `create` and `describe`.

```text
usage: hermes profile [-h]
                      {list,use,create,delete,describe,show,alias,rename,purge-identity,migrate-identity,export,import,install,update,info} ...
```

and from the verb list:

```text
    list                List all profiles
    create              Create a new profile
    describe            Read or set a profile's description (used by the
                        kanban orchestrator)
```

### C4. `hermes kanban notify-subscribe --help`

Used for: the options shown in CONTRACT A7.

```text
usage: hermes kanban notify-subscribe [-h] --platform PLATFORM
                                      --chat-id CHAT_ID
                                      [--thread-id THREAD_ID]
```

### C5. `hermes profile create --help`

Used for: the `--description` flag in ADOPTION C5.

```text
usage: hermes profile create [-h] [--clone] [--clone-all]
                             [--clone-from SOURCE] [--clone-channels]
                             [--sync-imports] [--no-alias] [--no-skills]
                             [--description DESCRIPTION]
                             profile_name
```

### C6. `hermes kanban boards --help`

Used for: boards as isolated queues; the verb `create`.

```text
Boards let you separate unrelated streams of work (projects, repos, domains)
into isolated queues. Each board has its own DB, workspaces directory, and
dispatcher loop — tasks on one board cannot collide with tasks on another. The
first board is 'default' and always exists.
```

### C7. `hermes kanban boards rm --help`

Used for: undoing a trial board (ADOPTION C5, step 1).

```text
  --delete    Hard-delete the board directory instead of archiving it. Default
              is to move it to boards/_archived/ so it's recoverable.
```

### C8. `hermes tools --help`

Used for: undoing an enabled toolset (ADOPTION C5, step 1).

```text
usage: hermes tools [-h] [--summary] {list,disable,enable,post-setup} ...
```

### C9. `hermes kanban list --help`

Used for: the options of the inspection command in ADOPTION C4b.

```text
usage: hermes kanban list [-h] [--mine] [--assignee ASSIGNEE]
                          [--status {archived,blocked,done,ready,review,running,scheduled,todo,triage}]
```

### R. Read-only commands that were run

These were run to confirm they work and read only. Their output is the setup of the person who ran them, so only the first line, where it is a fixed heading, is shown.

| Command | Exit status | First line (fixed heading) |
|---------|-------------|----------------------------|
| `hermes profile list` | 0 | ` Profile          Model                        Gateway      Alias        Distribution` |
| `hermes kanban boards list` | 0 | `    SLUG                      NAME                          COUNTS` |
| `hermes kanban stats` | 0 | `By status:` |
| `hermes kanban assignees` | 0 | `NAME                  ON DISK   COUNTS` |
| `hermes kanban show <card-id>` | 0 | `Task <card-id>: <title>` |
| `hermes gateway status` | 0 | `✓ Gateway is running via the default-profile multiplexer` |
| `hermes skills list` | 0 | (a table titled "Installed Skills") |
| `python3 --version` | 0 | `Python 3.14.9` |

### Not run, and why

- `hermes kanban list`: the command was run once and refused in the session that wrote this project's prose (that session was not allowed to use the verb), so its listing was not seen. Its options come from C9. If it errors for you, use `hermes kanban stats`.
- The commands that create things: `hermes kanban create`, `hermes kanban notify-subscribe`, `hermes kanban boards create`, `hermes profile create`, `hermes tools enable` and `hermes tools disable`. Their flags come from `--help` only. No card, board, profile or subscription was created while writing this page.
- A bounded wait on a live card. The loop in CONTRACT A7 was run twice against real cards: once on a finished card (it printed a status of done and stopped at once) and once on a running card with a short limit (it stopped at the limit and printed a status of running). Its `sleep 30` and 600-second limit are defaults and were not run in full.

## What is not grounded

Some statements in this project are the author's reasoning or choice, not a sourced fact: the three layers, the Execution criteria, the example roles and lanes, the cap of two fix rounds, the thresholds of the decision table, the illustrative sizes in ADOPTION C2. They are marked as defaults where they appear. If you disagree, change them.
