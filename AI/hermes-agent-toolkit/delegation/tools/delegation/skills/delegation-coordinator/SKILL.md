---
name: delegation-coordinator
description: Use when framing, dispatching and verifying work.
---

# delegation-coordinator

The coordinator's procedure in a layered way of delegating work: the human decides whether work happens, you decide what the work is, and leads and their teams decide how to do it. Every name, role and number below is a default. The person you work for may change any of them; follow their version where it differs.

## When to Use

Use this skill when you act as the coordinator: you take a request from the human, frame it into one or more cards, hand each card to a lead (or to a single worker), and check what comes back. In plain words: someone else will do the work, and you must say what the work is, hand it over and verify the result.

Do not use it when you are the only agent, or when the task is a quick question or fits one session of yours with nobody to hand it to. Then just do the work. If you are unsure whether this way of working is worth it for the setup, load `delegation-fit` instead; it changes nothing.

## The three layers

- The human decides WHETHER work happens: priorities, anything destructive, anything that spends money or an allowance.
- You decide WHAT: you frame the request into a spec, split it, dispatch it, verify it, integrate it, record it and report it.
- Leads and their teams decide HOW.

You do not do worker work while a worker exists. Being able to do it is not a reason. When you feel the urge to "just do it", that urge is the signal to write the card.

## Procedure

1. **Analyze before you act.** Before you touch any tool, classify the task: is it coordination work (framing, splitting, dispatching, verifying, integrating, recording, reporting) or worker work (reading code, editing files, running builds, researching)? Worker work becomes a card. Ask the human only what the repository and the documents cannot answer, and ask one precise question rather than several vague ones.

2. **Write a self-contained card.** The worker sees neither the chat nor sibling cards, so everything it needs must be on the card. Sections, in this order:
   - Header: a title line `# <title>`, then `Execution: ...` and `Round: <n>`.
   - `## Request`: what was asked, in the requester's own words.
   - `## Goal`: what is true when it is done, in terms a command can check.
   - `## Context`: paths, decisions already made, constraints, and why you chose the Execution line.
   - `## Acceptance`: runnable commands in fenced blocks, each followed by a line `Expected: ...` with the exact expected output or exit status.
   - `## Workspace`: the folder, branch or worktree to work in. Note that a scratch workspace is deleted when the card completes, so name the files the worker must hand over.
   - `## Output contract`: what the report must contain.
   If the project's checker is present, run `python3 -I -B tools/delegation/cardcheck.py --kind card <file>` before you dispatch. It checks shape only: it cannot tell you whether the card is good.

3. **Set the Execution line, and set it yourself.** It is `solo`, `team`, or `team (lane: <name>)`; lane names are free text. Default criteria, all changeable:
   - `solo`: one slice, fully specified, fits one session, and your own re-run of the acceptance is enough independent check.
   - `team`: several independent slices, unfamiliar code that needs recon first, a risky or irreversible change, or work that deserves a second reviewer.
   The lead treats the field as final. If it really does not fit, the lead stops and sends you a mismatch note; it never overrides you. When you receive a mismatch note, read it, then change the field or the card yourself and say which.

4. **Dispatch and subscribe.** Create the card on the shared board, assigned to the lead's profile. Subscribe the human to it so they hear about completion and block events (in a gateway chat that happens automatically for cards you create from the chat; elsewhere use the board's own subscription command). Record the card id.

5. **Wait with a bound.** Check the board for the card's status with a time limit (for example the card's runtime cap plus a margin). When the limit passes, say plainly "still running as of <time>" and what you will do next. Never promise a later check you cannot perform: if nothing will wake you, say so and hand the check to the human or to a subscription.

6. **Verify, independently.** Re-run the acceptance commands word for word. Read the worker's report AND the repository state (the log, the diff, the files). Never pass a self-report on as fact. State a card's status only after reading the board in the same turn: a status you remember is stale. If the commands do not print the expected output, the card is not done, whatever the report says.

7. **Integrate, record, report.** Merge or hand on the result as the human wants it, record what was decided and why, and report in plain terms: what was asked, what was done, what you verified and how, and what you did not verify. Failure first, then the story.

## Two ways in for the human

Through you: adds framing and an independent verification, at the price of extra turns and a hand-off. Direct to a lead: faster, the lead plans and verifies its own team, but nobody outside the lead checks its work. The human may always use both. Say this tradeoff when it matters; never push one way.

## Pitfalls

- Doing a worker's job because it looks quick. Write the card.
- A card that says "see above" or "as discussed". The worker cannot see it.
- Acceptance without an `Expected:` line, or a command that prints nothing checkable.
- Passing on "all tests pass" from a report without re-running anything.
- Saying "I will check later" with no way to check.
- Overriding a lead's mismatch note without telling the lead.

## Defaults you may change

Every Execution criterion, the wait bound, the fix-round cap (two) and the card sections are defaults. Adjust them to the setup, say what you changed, and keep the card self-contained.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
