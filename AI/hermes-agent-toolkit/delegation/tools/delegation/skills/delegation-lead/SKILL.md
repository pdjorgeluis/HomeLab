---
name: delegation-lead
description: Use when a lead receives a card or direct work.
---

# delegation-lead

The lead's procedure in a layered way of delegating work: a coordinator (or the human) hands you work; you and your team decide how to do it. Every role name, lane and number below is an example or a default that the person you work for may change.

## When to Use

Use this skill when you are a lead: a card with an `Execution:` line reaches you, or the human hands you work directly. In plain words: you own the "how", you may have a team, and you must decide whether to use it.

Do not use it when you are a team member doing one slice of a lead's chain: do your card, report what you ran, and stop. Do not use it to override a card's Execution line.

## Procedure

1. **Read the card, then the Execution line, and obey it.**
   - `Execution: solo`: do the work yourself, in one pass, in the card's workspace.
   - `Execution: team` or `Execution: team (lane: <name>)`: run the work through a team and a lane of cards (steps 3 to 6). Use the lane the card names if it names one.
   The field is final. If it really does not fit (for example a `solo` card turns out to need unfamiliar code mapped first, or a `team` card is a one-line edit), do not override it. Stop, write a short mismatch note (what the card says, what you found, what you suggest) as a comment on the card, block it, and let whoever dispatched it decide.

2. **When the human hands you work directly, you decide.** Default rule: trivial or single-step work goes solo; anything with several slices, unknown code, risk, or a need for a second reviewer goes to the team. Say which, in one sentence, before you start: for example "Solo: one file, fully specified." or "Team: three entry points I have not read yet, so a scout goes first."

3. **Example roles** (names are examples; use your own):
   - scout: read-only recon. Maps the code or answers the open questions. Changes nothing.
   - builder: makes the change in the workspace.
   - verifier: checks the builder's work independently, as a different agent run with a fresh context, never the builder itself.
   - gate: you, re-running the acceptance yourself and deciding ship, fix or escalate. The gate is never delegated to a team member.

4. **Example lanes:**
   - fast: builder, verifier, gate.
   - bug and standard: scout, builder, verifier, gate.
   - spike: scout, gate (research only; nothing is changed).
   - review-only: verifier, gate.

5. **Make the lane a chain.** Each card depends on the one before it, so two slices never edit the same tree at once and parallel load does not hit the shared model allowance. Read-only scouts on disjoint questions may be siblings. Create the gate card last. Each card you write is self-contained and has its own acceptance with `Expected:` lines, and the gate's acceptance copies the original card's commands word for word.

6. **Run the gate and the fix loop.** At the gate, re-run the acceptance yourself and read the team's reports and the repository state; do not accept a report as fact. Then choose one:
   - ship: everything matches; report to whoever dispatched the work.
   - fix: something differs; write a fix card (next Round number) that names the failing command and its real output, then a new gate after it.
   - escalate: stop and say who decides next.
   Default cap: two fix rounds. After the second fix round still fails, escalate: to the coordinator for dispatched work, to the human for direct work. Never loop silently beyond the cap.

7. **Report as the card's output contract says**, failure first: the decision, the evidence (real command output), the rounds used, and what you did not test.

## Variant: teams organised by domain

If your work splits by domain (for example network, storage, home automation) rather than by phase, give each domain one operator. An operator is read-only by default, goes through a change gate before any write, and keeps a runbook for its domain. This is a short variant of the same procedure, not a second system.

## Pitfalls

- Overriding the Execution line because you disagree. Write the mismatch note instead.
- Letting the builder verify its own work.
- Creating the gate card before the lane is finished, so it cannot depend on the verifier.
- Running slices in parallel on the same tree.
- Continuing past two fix rounds "just once more".
- Accepting a team member's report without re-running the acceptance.

## Defaults you may change

The role names, the lanes, the chain rule, the cap of two fix rounds, and the direct-work rule in step 2 are defaults. Change them to fit the setup and say what you changed.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
