# Leads and their teams (Part B)

**Abstract.** A lead is the agent that owns the "how". When a card reaches it, the lead obeys the card's `Execution:` line; when the human hands it work directly, the lead chooses between doing the work alone and running a team. A team is a chain of cards (for example scout, builder, verifier, gate) in which each card depends on the one before it, closed by a gate where the lead re-runs the acceptance and decides to ship, fix or escalate, with a default cap of two fix rounds. Every role, lane and number on this page is an example or a default that you may change.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

This page is the lead's side of the contract in [CONTRACT.md](CONTRACT.md). It assumes you know what a card is and what the `Execution:` line means. The sources for outside claims are in [GROUNDS.md](GROUNDS.md). To decide whether you need any of this, read [ADOPTION.md](ADOPTION.md).

## B1. Who decides: solo or team

There are two situations, and they have different owners.

**A card reaches the lead.** The `Execution:` line is final: obey it.

- `Execution: solo`: the lead does the work itself, in one pass, in the card's workspace.
- `Execution: team` or `Execution: team (lane: <name>)`: the lead runs the work through a team and a lane of cards (B2 and B3). If the card names a lane, use that lane.
- If the field really does not fit, the lead does not override it. It stops, writes a mismatch note (see [CONTRACT.md](CONTRACT.md) A4) and sends it back to whoever dispatched the card.

**The human hands the lead work directly.** No card exists, so the lead decides itself. The default rule: trivial or single-step work goes solo; anything with several slices, unknown code, risk, or a need for a second reviewer goes to the team. The lead says which, in one sentence, before it starts. Two examples of that sentence:

- "Solo: one file, fully specified, and I can check it myself."
- "Team: three entry points I have not read yet, so a scout goes first, and the change is hard to undo."

Saying it aloud is the point. It gives the human one chance to say "no, use the team" or "no, just do it" before work starts, and it leaves a record of why the lead chose as it did.

## B2. Example roles and lanes

Everything in this section is an example. Use other names, fewer roles or more. What matters is that each duty has an owner and that checking is done by someone other than the one who built.

| Example role | Duty | May change things? |
|--------------|------|--------------------|
| scout | Read-only recon: maps the code, answers the open questions, lists risks | No |
| builder | Makes the change in the workspace and reports what it ran | Yes, in its workspace |
| verifier | Checks the builder's work independently, as a different agent run with a fresh context, never the builder itself | No (it reports findings) |
| gate | The lead itself: re-runs the acceptance and decides ship, fix or escalate | Writes fix cards; does not edit the work |

A verifier is only independent if it did not build the thing and does not share the builder's context. Where you have separate profiles, give the roles different ones; where you have fewer profiles than roles, at least use a fresh session for the verifier. The outside source for the pattern in which one agent produces and another evaluates, in a loop, is a published workflow description: "one LLM call generates a response while another provides evaluation and feedback in a loop" (GROUNDS X6), and the same source says the pattern works best "when we have clear evaluation criteria" (GROUNDS X7), which is why every card here carries acceptance commands with expected output.

Example lanes. A lane is just an agreed order of roles for a kind of work:

| Example lane | Roles, in order | For |
|--------------|-----------------|-----|
| fast | builder, verifier, gate | A small, well-understood change that still deserves a second look |
| bug | scout, builder, verifier, gate | A defect whose cause is not yet known |
| standard | scout, builder, verifier, gate | Ordinary feature work in code nobody has mapped yet |
| spike | scout, gate | Research only; nothing is changed, the gate checks the answer |
| review-only | verifier, gate | Someone else built it; you only need an independent check |

The names are free text on the `Execution:` line (`team (lane: bug)`), and nothing in the checker knows what they mean. A lane is a habit you write down, not a mechanism.

## B3. Cards in a lane are a chain

Create the cards of a lane as a **chain**: each card depends on the one before it. Do not create them as siblings that run side by side. Three reasons:

1. **Slices never edit the same tree at once.** A builder and a verifier on the same worktree at the same moment is how one overwrites the other.
2. **The shared model allowance is not hit by parallel load.** If several workers draw on one allowance, a fan-out asks for all of it at once and can run into the allowance's limits. A chain spends it one step at a time.
3. **The board enforces the order for you.** On a Hermes board, "The dispatcher promotes todo → ready when all parents are done." (GROUNDS H3.) A card whose earlier card is not finished simply waits.

One exception is safe: **read-only scouts on disjoint questions may be siblings**, because none of them changes anything and their questions do not overlap. A later card can depend on all of them.

**The gate card is created last,** after the cards it checks, so it can depend on the last of them and so it can copy their acceptance commands word for word.

Hermes's own collaboration patterns list the same shape: "role chain: scout → editor → writer" (the board's P2 pipeline; GROUNDS H10). Each card carries what the next needs. When a card depends on an earlier one, "A parent link is not just a scheduling gate — it is the context handoff channel from a completed card to a new one." (GROUNDS H14.) Still, write decisions into each card's Context, because the next worker should not have to guess why.

A sketch of the commands to create a standard lane (flags per `hermes kanban create --help`, GROUNDS C2; the ids are placeholders, and this is not a transcript of a run):

```bash
hermes kanban create "Scout: map the entry points" --assignee <scout-profile> --body-file scout.md
hermes kanban create "Build: package rework"       --assignee <builder-profile> --parent <scout-card-id> --body-file build.md
hermes kanban create "Verify: package rework"      --assignee <verifier-profile> --parent <builder-card-id> --body-file verify.md
```

The lead does not hand the gate to anyone. When the verifier's card is done, the lead runs the gate itself (B4). A gate card is still useful as a record: it holds the acceptance commands and the decision text. Check it with the checker as a gate: `python3 -I -B tools/delegation/cardcheck.py --kind gate <file>`.

## B4. The fix loop

At the gate, the lead:

1. Re-runs every acceptance command itself, in the builder's workspace. It does not accept a report as fact.
2. Reads the reports of the earlier cards and the repository state (log and diff).
3. Chooses exactly one of three outcomes:

| Outcome | When | Next |
|---------|------|------|
| ship | Every command prints its expected output; the diff matches the request; the verifier's findings are closed | Report to whoever dispatched the work |
| fix | A command differs or a finding is open, and the cap has not been reached | Write a fix card (the next Round number) that names the failing command and its real output, then a new gate after it |
| escalate | The cap is reached and something still fails; or the request cannot be met as written; or the change would be destructive | Stop, and say who decides next |

**Example default cap: two fix rounds.** Round 1 is the first pass; Round 2 is the first fix; Round 3 is the second fix. If the gate after Round 3 still says fix, it says escalate instead. The number two is a default: it is small enough that a stuck lane stops quickly, and large enough that an honest slip is repaired. Change it if you like, but never remove the cap: an uncapped loop is how a stuck task spends an allowance unnoticed.

**Escalate to whoever dispatched the work:** the coordinator for dispatched work, the human for direct work. The escalation names the failing command, its real output, what was tried, and what the lead suggests.

A fix is a **new dependent card, not a reopened one**. Hermes treats finished cards as history: "Completed cards are immutable history — their context flows forward through the parent link." (GROUNDS H11.) A fix card as an example (saved to a file, it passes the checker; the outer fence has four backticks because the card itself contains a fenced block):

````
# Fix: greeter package rework, failing import check

Execution: team (lane: standard)
Round: 2

## Request

The gate for Round 1 found that `import greeter` fails from a clean checkout.

## Goal

`python3 -c "import greeter; print(greeter.greet('Ada'))"` prints `Hello, Ada!` from a clean checkout of the branch.

## Context

Round 1 output of the failing command: `ModuleNotFoundError: No module named 'greeter.core'`. The builder's report says the command passed; it was run from the builder's own folder, which had a stale build. Fix the package layout, not the test.

## Acceptance

```
python3 -c "import greeter; print(greeter.greet('Ada'))"
```
Expected: prints `Hello, Ada!`.

## Workspace

The same worktree and branch as Round 1.

## Output contract

Changed files, the real output of the command above, and the cause in one sentence.
````

## B5. Variant: teams organised by domain

Some work splits by area of responsibility, not by phase. A home-lab setup might have a network domain, a storage domain and a home-automation domain. For that, give each domain **one operator** (an agent with one area) and keep three rules:

- **Read-only by default.** An operator inspects and reports. It changes nothing on its own.
- **A change gate before any write.** Before an operator writes, restarts or deletes anything, a gate (the lead, or the human for the dangerous ones) approves a short description of the change, its rollback and its check.
- **A runbook per domain.** The operator keeps a short file of the steps it follows, what it may do alone, and what always needs approval. It reads its runbook at the start of each job.

This is the same procedure with different slicing, not a second system: the card still has acceptance with expected output, the lead still gates, and the fix loop still has a cap.

## Worked example: one team card, end to end

The coordinator hands the lead [`card-team.md`](../tools/delegation/example/card-team.md): rework a toy tool into a package. The Execution line is `team (lane: standard)`, so the lead runs the standard lane.

| Step | Card | Who | What it produces |
|------|------|-----|------------------|
| 1 | Scout | scout | A map of the three entry points; nothing changed |
| 2 | Build (depends on 1) | builder | The change on a new branch, and a report of what was run |
| 3 | Verify (depends on 2) | verifier | A list of findings, each reproducible with a command |
| 4 | Gate (depends on 3; created last) | the lead | A decision: ship, fix or escalate, using [`gate.md`](../tools/delegation/example/gate.md) |

At the gate, suppose the lead's re-run of `python3 -c "import greeter; print(greeter.greet('Ada'))"` fails although the builder reported success. The lead writes a Round 2 fix card (as in B4), a new gate, and runs again. If Round 3 still fails, it escalates to the coordinator with the real output. The coordinator then re-frames, asks the human, or stops.

## What can go wrong

- **A builder that checks itself.** If the same agent run builds and verifies, the verification is not independent. Use another run.
- **Slices that overlap.** Two cards that edit the same file in parallel. Make the lane a chain.
- **Acceptance that cannot fail.** A command that always prints something plausible. Write commands whose output differs when the work is wrong.
- **A lead that negotiates with the Execution line.** If the line is wrong, the lead writes a mismatch note. It does not quietly change the plan.
- **A cap that is only a suggestion.** Write the cap into the gate card so it is read each time.
