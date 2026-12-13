# The card contract (Part A)

**Abstract.** In a layered way of delegating, the human decides whether work happens, a coordinator decides what the work is and hands it over on a self-contained card, and a lead decides how to do it. This page is the contract between the coordinator and the lead: how the card is written, who sets the `Execution:` line and what it means, how the coordinator verifies the result, and how everyone waits without making promises they cannot keep. Everything here is a proposal. Every name, role and number is a default that you may change.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

If you are still deciding whether to adopt any of this, read [ADOPTION.md](ADOPTION.md) first. If you want the lead's side, read [TEAMS.md](TEAMS.md). Every outside claim on this page is listed with its source in [GROUNDS.md](GROUNDS.md).

## Words used on this page

| Word | Meaning here |
|------|--------------|
| human | The person the agents work for. |
| coordinator | The agent that takes the human's request, frames it, hands it over, verifies it and reports. |
| lead | The agent that receives a card from the coordinator (or work from the human) and decides how to do it. |
| team member | An agent a lead hands part of the work to. "Scout", "builder", "verifier" and "gate" are example roles, not required ones. |
| worker | Anyone, lead or team member, who executes a card. |
| card | One piece of work with a written spec. In Hermes it is a task on the shared board; this project calls it a card. |

None of these names has to be yours. Rename the roles, merge two of them, or drop one: the contract still holds as long as each duty below has an owner.

Hermes already documents the shared board and agent profiles, so this page does not repeat how they work. See the official pages for [kanban](https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban) and [profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles). The board's own description is: "Hermes Kanban is a durable task board, shared across all your Hermes agents, that lets multiple named agents collaborate on work without fragile in-process subagent swarms." (Hermes docs, kanban page; see GROUNDS H1.)

## A1. Three layers

| Layer | Decides | Does |
|-------|---------|------|
| human | WHETHER work happens: priorities, anything destructive, anything that spends money or an allowance | Asks, approves, accepts or rejects |
| coordinator | WHAT the work is | Frames the request into a spec, splits it, dispatches, verifies, integrates, records, reports |
| lead and its team | HOW the work is done | Plans the steps, does or delegates them, checks its own work, reports |

One rule keeps the layers apart: **the coordinator does not do worker work while a worker exists.** Being able to do it is not a reason. When you, as a coordinator, feel the urge to "just do it", that urge is the signal to write the card. A coordinator that edits files itself stops verifying independently, because it is now checking its own work.

Hermes's board guidance states the same convention for its own roles: "the convention (encoded in the auto-injected kanban guidance) is that worker agents don't fan out or route unrelated work, and orchestrator agents don't execute implementation work." (GROUNDS H2.) This project's coordinator is what that sentence calls an orchestrator.

The rule has an honest limit. If there is no worker (a one-agent setup, or the worker is down), the coordinator may do the work and says so in its report. The rule protects the case where a worker exists.

## A2. Analyze before acting

Before the coordinator touches any tool for a request, it classifies each part of the task:

- **Coordination work**: framing, splitting, choosing the Execution line, dispatching, verifying, integrating, recording, reporting.
- **Worker work**: reading code, editing files, running builds, researching a topic, writing a draft.

Coordination work it does itself. Worker work becomes a card. Then it asks the human only what the repository and the documents cannot answer: read the files, the board and the docs first, and ask one precise question, not a list of vague ones. A question the repository could have answered wastes the human's time and teaches them that the coordinator did not look.

## A3. A card is self-contained

A worker sees its card and the results of the cards it depends on. It does not see the chat the request came from, and it does not see sibling cards. Hermes lists what a worker is given: the `hermes kanban context` command is described as printing "the full context a worker sees for a task (title + body + parent results + comments)" (GROUNDS C1). The chat the request came from is not among them. So every fact the worker needs goes on the card.

A card has these parts, in this order. The checker (`tools/delegation/cardcheck.py`) knows exactly these names.

| Part | What goes in it |
|------|-----------------|
| Title line | `# <short title of the work>` |
| `Execution:` | `solo`, `team` or `team (lane: <name>)`; see A4 |
| `Round:` | A positive whole number: 1 for the first card of a piece of work, 2 for the first fix card, and so on |
| `## Request` | What was asked, in the requester's own words |
| `## Goal` | What is true when the work is done, in terms a command can check |
| `## Context` | Paths, decisions already made, constraints, the reason for the Execution line |
| `## Acceptance` | Runnable commands in fenced blocks; after each block a line `Expected: ...` with the exact expected output or exit status |
| `## Workspace` | The folder, branch or worktree to work in |
| `## Output contract` | What the worker's report must contain |

Two practical points that follow from how Hermes treats workspaces. A scratch workspace "is ephemeral by design" and is deleted when the card completes (Hermes docs, GROUNDS H9), so say in the Output contract which files the worker must hand over, or give it a worktree or a named folder to keep. And if a card depends on an earlier one, the earlier card's summary and metadata travel with it, but the repository state does not explain why a change was made, so put the decisions in the Context.

A filled example is in [`tools/delegation/example/card-solo.md`](../tools/delegation/example/card-solo.md). The unfilled template is `tools/delegation/templates/card.md`. The checker rejects the template on purpose, so you cannot dispatch it by accident:

```bash
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/example/card-solo.md
python3 -I -B tools/delegation/cardcheck.py --kind card tools/delegation/templates/card.md
```

The first prints `PASS` and `RESULT: OK`; the second prints one `FAIL` line per problem and `RESULT: INVALID`. The real output of both is in the [README](../README.md).

To hand a checked card over on a Hermes board, create a card from the file. The flags below are taken from `hermes kanban create --help` (GROUNDS C2):

```bash
hermes kanban create "Add a --shout flag to the greeter tool" --assignee <lead-profile> --body-file card.md
```

An agent with the board tools does the same through its `kanban_create` tool. Use `--parent <earlier-card-id>` when the card must wait for an earlier one.

## A4. The Execution line

The coordinator sets the `Execution:` line on every card. It has three values, written exactly like this (keywords in lower case; lane names are free text):

```
Execution: solo
Execution: team
Execution: team (lane: <name>)
```

Recommended criteria. These are defaults; change them to fit your setup.

| Choose | When |
|--------|------|
| `solo` | One slice, fully specified, fits one session, and the coordinator's own re-run of the acceptance is a sufficient independent check |
| `team` | Several independent slices; unfamiliar code that needs recon first; a risky or irreversible change; or work that deserves a second reviewer |
| `team (lane: <name>)` | The same, and you want a particular lane of cards (the lane names in [TEAMS.md](TEAMS.md) are examples) |

If you cannot decide, ask what a failure would cost and who would catch it. A failure that is cheap and that your own re-run would catch is solo. A failure that is expensive, hard to undo, or that only a second pair of eyes would catch is team.

**The lead treats the field as final.** If the field really does not fit (a `solo` card turns out to need unfamiliar code mapped first; a `team` card turns out to be a one-line edit), the lead stops, writes a mismatch note and sends it back. It never overrides the field. The coordinator decides what happens next. A mismatch note can be short:

```
Mismatch note (card t_example, Round 1)
Card says: Execution: solo.
Found: the flag is read in three places, one of them in a script I was told not to touch.
Suggest: Execution: team (lane: standard), starting with a scout for the three entry points.
Done so far: nothing changed; workspace untouched.
```

In Hermes, the lead posts the note as a comment on the card and blocks it (the board tools are `kanban_comment` and `kanban_block`; see the kanban page). The coordinator then changes the field or the card itself, tells the lead what it changed, and lets the card run again. Whoever dispatched a card owns its Execution line; whoever received it owns the mismatch note.

## A5. The coordinator verifies

The coordinator's value is the independent check, so it never passes a self-report on as fact. For each returned card:

1. Read the board for the card's status (see below).
2. Read the worker's report.
3. Read the repository state: the log, the diff, the files. The report says what the worker believes happened; the repository shows what did.
4. Re-run the acceptance commands word for word, in the card's workspace or the integrated tree, and compare each result with its `Expected:` line.
5. Decide: the card is done only if every command prints what it should. If one differs, the card is not done, whatever the report says; write a fix card, or ask the lead to.
6. Report in plain terms: what was asked, what was done, what you verified and how, and what you did not verify. Failure first.

**State a card's status only after reading the board in the same turn.** A status you remember from earlier is stale: workers finish, block and crash while you are doing something else. "The card is done" is acceptable only right after you read it as done. Say "as of <time>" when you report a status that may have changed.

## A6. Two ways in for the human

| Way in | What it adds | What it costs |
|--------|--------------|---------------|
| Through the coordinator | Framing (the request becomes a spec) and independent verification (someone re-runs the acceptance) | Extra turns for framing and checking; one more hand-off |
| Direct to a lead | Speed: the lead plans and verifies its own team, with no hand-off in front | Nobody outside the lead checks its work; the framing is only as good as the human's request |

The human may always use both: direct for a quick or well-understood job, through the coordinator for anything risky, long, or worth a second look. A coordinator never complains about the direct route. A lead that receives work directly follows the rules in [TEAMS.md](TEAMS.md) B1 and escalates to the human, not to the coordinator.

## A7. Notifications and waiting

**Subscribe the human to each card** so they hear about it without asking. On a Hermes board, a card created from a gateway, terminal-UI or desktop chat is subscribed for you: "A gateway, TUI or Desktop chat that creates a task is subscribed to its completion and block events by default; a classic CLI, cron or scripted create is not" (GROUNDS H8). For a card created some other way, subscribe explicitly with `hermes kanban notify-subscribe <card-id> --platform <name> --chat-id <id>` (its required options, per `hermes kanban notify-subscribe --help`; GROUNDS C4). A subscription cleans up after itself: "A subscription removes itself automatically once the task reaches done or archived; no cleanup needed." (GROUNDS H7.)

**Wait with a bound.** Waiting for a card is a loop with a limit, not a promise. A sketch, which reads the board and stops at a card's end state or at the limit (ran against a real card and returned its status; the limit and interval are defaults):

```bash
card=<card-id>; limit=600
deadline=$(( $(date +%s) + limit ))
while [ "$(date +%s)" -lt "$deadline" ]; do
  status=$(hermes kanban show "$card" | sed -n 's/^  status: *//p')
  case "$status" in done|blocked|archived) break;; esac
  sleep 30
done
echo "status as of $(date -u +%H:%MZ): ${status:-unknown}"
```

When the limit passes with the card still running, say so: "still running as of 02:03Z". Then say what happens next, and only what you can actually do.

**Never promise a later check you cannot perform.** "I will check back in an hour" is a promise only if something will wake you in an hour: a scheduled job, a subscription that wakes your session, or the human's next message. If nothing will, say instead "I cannot check later; the card is subscribed to you and you will be told when it ends." An unkept promise is worse than an honest "I will not know".

## Putting it together: one solo card, end to end

1. The human writes: "Can greeter print its greeting in capital letters when I pass --shout?"
2. The coordinator classifies (A2): framing and verifying are its own; editing the tool is worker work. It reads the repository and finds one file and one test file, so nothing needs asking.
3. It writes the card ([`card-solo.md`](../tools/delegation/example/card-solo.md)), sets `Execution: solo` (A4: one slice, fully specified, its own re-run is enough), runs the checker, creates the card assigned to a worker, and confirms the human is subscribed (A7).
4. It waits with a bound. The worker's report arrives.
5. It reads the board in the same turn, reads the report, reads the diff, and re-runs the three acceptance commands (A5). All three print what they should.
6. It reports to the human: asked, done, verified how, not verified.

The team version of the same story is in [TEAMS.md](TEAMS.md).

## What the checker does and does not do

`cardcheck.py` checks shape: the title, one `Execution:` line with a valid value, one `Round:` line with a positive whole number, the six sections each present once with some text, and that every fenced block in Acceptance is followed by an `Expected:` line. It cannot tell you whether the card is clear, whether the commands are the right ones, whether the Expected text is true, or whether the Execution line is wise. It is a seat belt, not a driver. The full list of limits is in [ADOPTION.md](ADOPTION.md) C7.
