# Adoption fit (Part C)

**Abstract.** This page lets you, or your own agents, judge whether a layered way of delegating work is worth adopting before anything is installed. It states what the system assumes, what it costs and when it helps, then gives a decision table (eight yes/no questions, three outcomes) and a list of read-only commands that answer the questions. Read this page alone: it is written so that nothing else is needed to say "adopt fully", "minimal first step" or "do not adopt", with reasons.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page asks you to install, create or change anything. The system is a proposal, never a requirement, and every name, role and number in it is a default that you may change. If you decide against adopting it, that is a good outcome of reading this page, not a failure.

## The system in one minute

(For an agent that has read nothing else.)

- **Three layers.** The human decides whether work happens. A coordinator decides what the work is, writes it as a self-contained card, hands it over, verifies the result by re-running the acceptance commands, and reports. A lead decides how the work is done, alone or with a team.
- **The card.** A text file with a title, an `Execution:` line (`solo`, `team` or `team (lane: <name>)`), a `Round:` number and six sections: Request, Goal, Context, Acceptance (runnable commands, each followed by `Expected:`), Workspace, Output contract.
- **The team.** For bigger work a lead runs a chain of cards (for example scout, builder, verifier), then a gate where it re-runs the acceptance and decides ship, fix or escalate. The default cap is two fix rounds.
- **The parts.** Documents (this folder's `docs/`), three skills (`delegation-coordinator`, `delegation-lead`, `delegation-fit`), card and gate templates, worked examples, a small checker that tests the shape of a card file, and an installer that only adds the three skills.
- **The board.** The cards live on a shared task board. Hermes documents the board and agent profiles itself; see its pages for [kanban](https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban) and [profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles).

The details are in [CONTRACT.md](CONTRACT.md) (coordinator to lead) and [TEAMS.md](TEAMS.md) (lead and team). You do not need them to judge fit.

## How to use this page (steps for an agent)

1. Read C1 to C3 below (about five minutes).
2. Run the read-only commands in C4b, only the ones you need. They change nothing. If you are not sure a command is read-only, do not run it; ask.
3. Fill the decision table in C4a: yes, no, or unknown, each with its evidence. Unknown counts as no, and you say so.
4. Count the yes answers and apply the rule: do not adopt, minimal first step, or full layering.
5. Report in the format of C4c: recommendation first, then the table, the reasons, the unknowns, and the first step if there is one.
6. Do not install anything or create any card. The human decides what happens next.

## C1. What the system assumes

| # | Assumption | Why the system needs it | How to check | If it is false |
|---|------------|-------------------------|--------------|----------------|
| 1 | More than one agent profile (now or soon) | The layers are different agents: a coordinator and at least one worker. Checking your own work is not independent checking | `hermes profile list` | With one agent there is nobody to hand cards to. Do not adopt |
| 2 | A shared task board all those agents can use | Cards are how work and results travel between agents | `hermes kanban boards list`, `hermes kanban assignees`, `hermes gateway status` | Without a board the contract has no channel. Do not adopt. Hermes also notes that "Without a running gateway, ready tasks stay where they are until one comes up" (GROUNDS H15), so a board with no running gateway will not start cards |
| 3 | A human who wants verified results more than speed | Verification and hand-offs take turns and time | Ask the human | If speed matters most, the extra steps will feel like friction; the system will be bypassed or resented |
| 4 | A model allowance that can absorb extra framing and verification turns | Every card is another session, and every verification is another set of turns | Ask the human about plan, caps and how often limits are hit | If you are already near a cap, adding sessions makes things worse, not better |

Smaller assumptions: Python 3.10 or newer for the installer and the checker (`python3 --version`); a Unix-like system (the tests ran on Linux only); and a single machine, because Hermes's board is "deliberately single-host" (Hermes kanban page, "Out of scope"; GROUNDS H16).

## C2. What it costs

These costs are reasoned from how the board works. They are not measurements of any setup, and the sizes are illustrations.

| Cost | Where it comes from | Illustrative size | How to watch it |
|------|--------------------|-------------------|-----------------|
| Extra turns for framing and verification | The coordinator analyzes the request, writes the card, checks it, hands it over, then re-runs the acceptance and reads the report. A lead's team repeats that inside the lane | A solo card adds at least three coordinator steps (frame, dispatch, verify) around the worker's own session. A four-card lane adds four worker sessions plus the gate | Count the sessions a piece of work used before and after |
| Latency from card hand-offs | A card waits until the board's dispatcher picks it up. The dispatcher is "a long-lived loop that, every N seconds (default 60)" (GROUNDS H12) does its pass | At the default tick, each hand-off can add up to about a minute before the next worker starts. A four-card chain can wait about four minutes in hand-offs alone, with no work done | Compare when a card became ready with when its worker started |
| Pressure on a shared allowance | Each card is a separate session, and each session re-sends its conversation on every turn | One published description of a multi-agent research system reports that "agents typically use about 4× more tokens than chat interactions, and multi-agent systems use about 15× more tokens than chats" (GROUNDS X3), and that such systems "require tasks where the value of the task is high enough to pay for the increased performance" (GROUNDS X4). That system and its tasks differ from yours; treat the figures as a warning about direction, not a forecast | Check your plan's usage page or logs before and after a week of use |
| Upkeep of the card templates | Templates, lanes and the skills drift away from how you really work. Someone has to keep them true | A short review whenever a card kind keeps being rewritten by hand | Count how many cards deviate from the template |

Outside advice points the same way as the table. Anthropic's guidance on building agents says: "we recommend finding the simplest solution possible, and only increasing complexity when needed" (GROUNDS X1), and "Agentic systems often trade latency and cost for better task performance, and you should consider when this tradeoff makes sense." (GROUNDS X2). The same write-up that reports the token figures lists "a rapid growth in coordination complexity" among the differences between multi-agent and single-agent systems (GROUNDS X5). This project agrees with the direction: it is for the cases where the trade is worth it, and C3 says which those are.

## C3. When it helps and when it does not

| Situation | Helps? | Why |
|-----------|--------|-----|
| Work with several independent slices | Yes | Slices become cards; a lead can chain them; the gate checks the whole |
| Long-running work | Yes | A card on a board outlives a session; Hermes says to use the board "when work crosses agent boundaries, needs to survive restarts, might need human input, might be picked up by a different role, or needs to be discoverable after the fact" (GROUNDS H4) |
| Risky or irreversible changes | Yes | A second reviewer and a cap on fix rounds stop a bad change from reaching the human unchecked |
| Repeatable kinds of work | Yes | A template and a lane are written once and reused; the checker keeps cards complete |
| Anything where independent verification matters | Yes | The coordinator re-runs the acceptance itself; the gate re-runs it again; reports are never accepted as fact |
| A task that fits one session | No | The framing, hand-off and verification cost more than the work |
| A quick question | No | Answer it. Do not write a card |
| A single agent | No | There is nobody to hand cards to, and nobody independent to check |
| Speed matters more than correctness | No | Every layer adds latency; the point of the layers is to catch mistakes |
| Work with no outcome a command can check (an essay's tone, a taste judgement) | Weak (this is a judgement, not a measurement) | The Acceptance section wants a runnable command with an expected output. For work without one, framing may still help, but the independent check is weaker |

A good test: take your last five pieces of work. How many were multi-slice, long, risky or repeated, and how many were a quick job? If most were quick jobs, the answer is probably "do not adopt".

## C4. The decision table and the read-only inspection list

### C4a. The table: eight yes/no questions

Answer each question yes or no from what you can observe. If you cannot observe it, ask the human; if you still cannot, write "unknown", which counts as no. (The same table, unfilled, is in `tools/delegation/templates/decision-table.md`.)

| # | Question | Observe or ask |
|---|----------|----------------|
| 1 | Is there more than one agent profile, or will there be? | `hermes profile list` |
| 2 | Is there a shared task board all of them can use? | `hermes kanban boards list`, `hermes kanban assignees`, `hermes gateway status` |
| 3 | Does the human want verified results more than speed? | Ask |
| 4 | Can the model allowance absorb extra framing and verification turns? | Ask |
| 5 | Is the work usually several slices, long-running, risky or repeated? | `hermes kanban stats`, `hermes kanban list --status done`; or ask |
| 6 | Does independent verification of results matter? | Ask |
| 7 | Is someone willing to keep the card templates up to date? | Ask |
| 8 | Is most work NOT quick, one-session tasks or single questions? | `hermes kanban list --status done`; or ask |

**Recommendation.** Count the yes answers.

| Yes answers | Recommendation | What it means |
|-------------|----------------|---------------|
| 0 to 3 | **Do not adopt** | The overhead will cost more than it returns. You can still copy a template or the checker on its own; nothing requires the rest |
| 4 to 6 | **Minimal first step** | One coordinator, one worker, solo cards only, the checker (C5, step 1). Answer the table again after a few cards |
| 7 or 8 | **Full layering** | A fair fit. Still add it one step at a time (C5) |

**Override:** if question 1 or question 2 is no, the answer is "do not adopt", whatever the count. Without a second agent and a shared board there is nowhere to hand a card.

These thresholds are defaults. A person may weigh the questions differently (for instance, treating question 3 as decisive). If so, use theirs and say that you did.

### C4b. The read-only inspection list

Each command below only reads. Run the ones you need. None of them creates, assigns, links, comments on, completes, blocks, archives or deletes anything, and none writes a file in your setup. (Each was checked against its `--help` text, and all but `hermes kanban list` were run while writing this page; see GROUNDS, section "Commands".)

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `hermes profile list` | The agent profiles that exist | 1 |
| `hermes kanban boards list` | The boards and their task counts | 2, 5 |
| `hermes kanban assignees` | Known profiles and how many cards each has | 1, 2, 5 |
| `hermes kanban stats` | Cards per status and per assignee on the current board | 2, 5, 8 |
| `hermes kanban list --status done` | Recent finished cards; add `--json` for machine-readable output | 5, 8 |
| `hermes kanban show <card-id>` | One card in full: body, comments, events | 5, 6 |
| `hermes gateway status` | Whether a gateway is running (it hosts the board's dispatcher) | 2 |
| `hermes skills list` | Which skills exist, so you can predict a name collision | (installer risk) |
| `python3 --version` | Python version, for the installer and the checker | (prerequisite) |

Notes. `hermes kanban list` could not be exercised in the session that wrote this page, because that session was not allowed to use that verb; its options come from `hermes kanban list --help`. If it errors for you, `hermes kanban stats` and asking the human are enough. The commands above read your real setup, so what they print can contain names and task titles: keep their output in your report to what the answer needs.

What you cannot observe, you ask. Questions to put to the human, in plain words:

- Question 3: "When a result has to be right and you can wait, or fast and probably right, which do you want more often?"
- Question 4: "Which plan or limits do your agents run under, and how often do you hit a limit now?"
- Question 6: "Would a wrong result cost you something real, such as lost data, a bad change or a wasted day?"
- Question 7: "Would you, or an agent you trust, keep the card templates up to date when they stop matching how you work?"

### C4c. The report to write

1. **Recommendation:** `do not adopt`, `minimal first step` or `full layering`.
2. **The table:** each question, yes / no / unknown, and the evidence (the command, or "asked").
3. **The count** and the rule that produced the recommendation (including any override).
4. **Reasons:** two or three sentences naming the questions that decided it.
5. **Unknowns:** what you could not observe, and the one question to ask for each.
6. **If not "do not adopt":** the first step, what it changes, how to undo it, what could break (C5).
7. **One honest sentence:** this is a heuristic; nothing here measures the benefit; the project was tested on Hermes only.

### C4d. Three worked judgments (invented setups)

**Setup A.** One agent profile, no plans for another. Answers: 1 no, 2 no (the default board exists but nothing else uses it), 3 yes, 4 yes, 5 no, 6 yes, 7 no, 8 no. Count: 3 yes, and question 1 is no. **Do not adopt.** Reasons: nobody to hand cards to; a quick-job workload. Keep the habit of writing acceptance commands with expected output; it costs nothing.

**Setup B.** A coordinator profile and two worker profiles on a shared board; mostly small code changes and a few risky ones; the human wants correct results; the plan has room. Answers: 1 yes, 2 yes, 3 yes, 4 yes, 5 no (mostly small), 6 yes, 7 yes, 8 no. Count: 6 yes. **Minimal first step.** Reasons: the structure exists but most work is small. Start with solo cards for the small changes and one second-worker check for the risky ones; answer again after about five cards.

**Setup C.** Five profiles including one with a research team and one with a build team; long multi-slice work, some irreversible; the human prefers verified results; the plan is generous; a maintainer exists. Answers: 1 to 8 all yes. **Full layering**, one step at a time (C5). Reasons: every assumption holds and most work is the kind that benefits. Do not install everything on the first day.

## C5. A minimal first step, and a ladder of increments

Each step says what it changes, how to undo it, and what could break. All numbers (such as "about five cards") are defaults. After every step you may stop; a step is only worth keeping if it earned its cost.

| Step | What it adds | What it changes | How to undo | What could break |
|------|--------------|-----------------|-------------|------------------|
| 0. Assess | Nothing; you read this page and fill the table | Nothing | Nothing to undo | Nothing |
| 1. **Minimal first step**: one coordinator, one worker, solo cards, the checker | A scratch board; one coordinator profile and one worker profile (existing or new); the `delegation-coordinator` skill in the coordinator's skills; the board tools enabled for the coordinator (GROUNDS H17); solo cards checked with `cardcheck.py` | A board and its cards; the coordinator profile's skills folder and, if you enable the board tools, its toolset configuration (the kanban page documents `hermes -p <coordinator> tools enable kanban`) | Archive the board (`hermes kanban boards rm <slug>` moves it aside; per its `--help`, "Default is to move it to boards/_archived/ so it's recoverable"); uninstall the skill; `hermes -p <coordinator> tools disable kanban` | A skill name already in use (the installer goes to `-alt`); a scratch workspace is deleted when its card completes, so a card that does not name its deliverables loses them; a coordinator who starts doing worker work (the skill forbids it) |
| 2. Independent check for risky cards | A second worker used only as verifier; `Execution: team` cards for risky changes, as a two-card chain (builder, then verifier) with the coordinator as gate | More cards; one more profile in use | Stop creating team cards; archive the scratch board | More latency; more allowance used per risky card; a verifier that shares the builder's context is not independent |
| 3. Add a lead | A lead profile with the `delegation-lead` skill; the coordinator hands team cards to the lead instead of to a builder | A profile and its skills folder | Reassign the cards to a worker; remove the skill | A lead that overrides the Execution line instead of writing a mismatch note; one more hand-off of latency |
| 4. Lanes and the fix loop | Scout, builder, verifier, gate as a chain, with the cap of two fix rounds | More cards per piece of work | Return to step 3's single-worker cards | A lane that costs more than the work; a cap that is ignored |
| 5. Domain teams (optional) | One operator per domain, read-only by default, a change gate before writes, a runbook per domain (TEAMS.md B5) | Profiles and their runbooks | Remove the operators' write permissions first, then the profiles | An operator that writes without the gate; a runbook that goes stale |

Two rules apply to every step. First, add one step at a time and run real work through it before the next. Second, after about five cards at a step, fill the decision table again with what you have seen: if the answers moved toward "do not adopt", step back. Anthropic's guidance says the same in its own words: "you should consider adding complexity only when it demonstrably improves outcomes" (GROUNDS X8).

Creating a profile and a scratch board, for step 1, is documented by Hermes. The flags used here are from `hermes profile create --help` and `hermes kanban boards --help` (GROUNDS C5, C6); the commands were not run against a live setup while writing this page:

```bash
hermes profile create <worker-profile> --description "<what this worker is for>"   # the description is what routing uses (GROUNDS P4)
hermes kanban boards create <scratch-board>
```

## C6. How to adopt without breaking an existing setup

What the installer does, and does not do:

- It adds exactly three skill folders (`delegation-coordinator`, `delegation-lead`, `delegation-fit`), each with one `SKILL.md`, and one manifest file that lists what it wrote.
- It never edits an existing profile, soul, instruction file, config, skill or board. It creates no profile, board or card.
- If a skill of the same name already exists and differs, it leaves it alone and installs ours as `<name>-alt`. A skill you edited after installing is treated the same way.
- `--dry-run` prints the plan and writes nothing. `--uninstall` removes only what the manifest lists, and keeps a file you edited (it prints `KEEP`) unless you add `--yes`.
- Without `--prefix` it writes under your real home folder, to Hermes's default skills location. A non-default profile has its own skills folder, so for a profile you copy the skill folder by hand; that case is untested.

How to keep the rest of your setup safe:

- **Start on a scratch board.** Hermes says: "Boards let you separate unrelated streams of work — one per project, repo, or domain — into isolated queues." (GROUNDS H6.) A trial board cannot collide with your real one.
- **One profile per agent.** Hermes warns: "Never point two agent processes at the same Hermes home." (GROUNDS P2.) Give the coordinator and each worker their own profile.
- **A profile is not a sandbox.** "A sandbox is what limits filesystem access. Agents are not sandboxes." (GROUNDS P3.) This system adds no isolation: a worker can reach whatever your user account can. Isolation is a separate decision, and the workspace and Output contract sections of a card only say where to work.
- **Your instructions win.** The skills are advice. If one conflicts with a rule you already have, follow yours and tell the skill's user.
- **Rollback.** Uninstall the skills (`python3 install.py --target hermes --uninstall`), archive the scratch board, and disable any toolset you enabled. The steps and their real output are in [INSTALL.md](INSTALL.md).

## C7. Honest limits

- **Tested on Hermes only.** Other targets follow the vendors' documented conventions and are untested; see [TARGETS.md](TARGETS.md). The installer, checker and scanner have unit tests that run without a network and without your home folder. No test of this project drives a live board, a live lead or a live lane of cards, so the method itself is not covered by tests.
- **No measured benefit.** This page contains no measurement that layered delegation improves results in any setup. The shape of the method comes from its author's own multi-agent setup; the cost reasoning in C2 follows from the mechanics of the board; outside sources (Anthropic's pages, in GROUNDS) describe other systems and are used for direction only. You are encouraged to measure: count sessions, hand-off waits and rework before and after.
- **What the checker does not check.** `cardcheck.py` tests shape only: a title, one `Execution:` line with a valid value, one `Round:` line with a positive whole number, six sections each present once with text, at least one fenced block under Acceptance with an `Expected:` line after each. It does not run the commands, does not compare the output, does not read the card for sense, does not judge whether solo or team was the right choice, and does not check that the lane or the roles exist. It cannot see the board.
- **The numbers are defaults.** Two fix rounds; the 0-3, 4-6, 7-8 thresholds; "about five cards"; the 600-second wait; the 60-second dispatcher tick (that one is Hermes's default, not this project's). Change any of them.
- **The skills are text.** They give a model a procedure to follow. They do not enforce it. A model can ignore them, and the board does not read the `Execution:` line.
- **The decision table is a heuristic.** It weights every question equally. A person may reasonably weigh them differently.
- **Name collisions.** An installed `-alt` copy still says `name: <original name>` inside. How Hermes behaves with two skills of one name was not tested.
- **Currency.** Written against Hermes v0.22.6 on 2026-12-13. Hermes changes; check the linked pages and GROUNDS before you rely on a detail.
