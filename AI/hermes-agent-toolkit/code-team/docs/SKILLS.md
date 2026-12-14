# The skills

**Abstract.** The project installs nine skills: two for the orchestrator (`code-lead-lanes`, `code-lead-spec`) and seven craft skills for the workers (`code-recon`, `code-build`, `code-rootcause`, `code-refactor`, `code-worktree`, `code-verdict`, `code-probe`). Each is a short procedure that a model reads when a card calls for that kind of work, and each ends in one of the four records or in a card for the next step. A skill is text and enforces nothing: it gives a worker a method, and a person reading the records finds out whether the method was followed.

As of 2026-12-14. This page states no behaviour of Hermes beyond the two rows it cites from [GROUNDS.md](GROUNDS.md).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

How the roles fit together is [METHOD.md](METHOD.md); the job descriptions are in [ROLES.md](ROLES.md); to install the skills see [INSTALL.md](INSTALL.md).

## 1. What a skill is here

A skill is a folder holding one `SKILL.md`: a few lines of frontmatter (name, a description of 60 characters or fewer that starts "Use when", a version) and a body with the same five parts every time: when to use it, the steps, what it does not do, the pitfalls, and related skills. On loading, the Skills page says "The agent only loads the full skill content when it actually needs it." (GROUNDS SL3); the nine cost little until a card calls for one.

Three things hold for every skill:

- **It enforces nothing.** Hermes says of its own skills that "The agent can modify or delete any skill." (GROUNDS SL2). A skill that says "never push" is a convention; the record's `Pushed: no` line and a person who reads it are the check.
- **It uses generic role words.** Scout, builder, verifier, orchestrator, human. It names no one.
- **It is self-contained.** A worker that has never seen this project should be able to do the job from the skill and its card alone. Where a skill needs a command, it shows a placeholder such as `<test command>`, or a git command that was run on a scratch repository (GROUNDS CM18).

## 2. The nine at a glance

| Skill | Role | Triggered by | Produces |
|-------|------|--------------|----------|
| [`code-lead-lanes`](../tools/code-team/skills/code-lead-lanes/SKILL.md) | Orchestrator | A ratified request, or a returned record | A GATE record; the next card |
| [`code-lead-spec`](../tools/code-team/skills/code-lead-spec/SKILL.md) | Orchestrator | A new request, a card that came back unclear | A spec for the human to ratify; self-contained cards |
| [`code-recon`](../tools/code-team/skills/code-recon/SKILL.md) | Scout | A question about the repository | A RECON record |
| [`code-build`](../tools/code-team/skills/code-build/SKILL.md) | Builder | A slice to build | A BUILD record |
| [`code-rootcause`](../tools/code-team/skills/code-rootcause/SKILL.md) | Builder | A bug whose cause is not understood | A BUILD record with a `## Cause` section |
| [`code-refactor`](../tools/code-team/skills/code-refactor/SKILL.md) | Builder | Restructuring with no change of behaviour | A BUILD record whose Red line is a deliberate breakage |
| [`code-worktree`](../tools/code-team/skills/code-worktree/SKILL.md) | Builder (read-only use by verifier and orchestrator) | Any card that names a branch and a worktree | No record of its own; the Branch, Worktree and Commits lines of a BUILD |
| [`code-verdict`](../tools/code-team/skills/code-verdict/SKILL.md) | Verifier | A BUILD record to judge | A VERDICT record |
| [`code-probe`](../tools/code-team/skills/code-probe/SKILL.md) | Verifier | Edge cases beyond the builder's claims | Criteria and findings inside a VERDICT |

## 3. How the skills hand off along a lane

The lanes are those of [METHOD.md](METHOD.md) section 3 and the [`lanes.md`](../tools/code-team/templates/lanes.md) template. The orchestrator's two skills open and close every lane; the craft skills do the work in between. Each arrow is a card whose parent is the card before it.

```
fast         code-lead-spec -> code-build (+ code-worktree) -> code-verdict (+ code-probe) -> code-lead-lanes (gate)
bug          code-lead-spec -> code-recon -> code-rootcause (+ code-worktree) -> code-verdict (+ code-probe) -> gate
standard     code-lead-spec -> code-recon -> spec ratified -> per slice: code-build or code-refactor -> code-verdict -> gate
spike        code-lead-spec -> code-recon -> code-build on a throwaway branch -> code-verdict -> gate
review-only  code-verdict (+ code-probe) -> gate; the author's BUILD record is written with the lines in code-build
```

On a fix round the gate creates a new builder card (carrying the verdict's blockers), then a new verifier card, then a new gate; the same two craft skills run again. Records pass forward as results of parent cards, never by one worker addressing another.

## 4. One section per skill

### 4.1 `code-lead-lanes`

- **When it triggers:** a request is ratified, a record has come back, or a decision between ship, fix and escalate is due.
- **What it produces:** the chain of cards and a GATE record in which the orchestrator re-ran the acceptance commands itself.
- **What it does not do:** run workers, choose commands, prove a verdict true, push or merge.
- **Carried by:** the orchestrator.

### 4.2 `code-lead-spec`

- **When it triggers:** a new request, a card that came back blocked because it was unclear, or a fix round that needs a new builder card.
- **What it produces:** a spec the human ratifies (goal, out of scope, slices, acceptance commands, constraints) and cards that a worker can finish without asking anything.
- **What it does not do:** ratify the spec, choose the lane, run the gate, or write product code.
- **Carried by:** the orchestrator.

### 4.3 `code-recon`

- **When it triggers:** a card asks how code behaves, where something is decided, what the test commands are, or whether a bug reproduces.
- **What it produces:** a RECON record: `Question:`, `Files changed: none`, Findings (each with a source), Commands run, Unknowns. The method inside: search before reading, trace one path, find the tests and commands, record sources as `path:line`, reproduce a bug without fixing it, mark the unknown with the scope of the search.
- **What it does not do:** change a file, fix, give a verdict word, or call a partial search complete.
- **Carried by:** the scout.

### 4.4 `code-build`

- **When it triggers:** a builder card with a slice, a branch, a worktree and acceptance commands; also a lone agent working without a board, where the human's request is the card.
- **What it produces:** a BUILD record with `Red:`, `Green:` and `Full suite:` lines that quote real output, the commit ids, `Pushed: no`, `Weakened tests: none` and what is Not done. The method inside: red, green, refactor, one behaviour at a time, each step on disk and in a commit; and when the card is wrong, block it with the evidence instead of building something else.
- **What it does not do:** judge its own work, widen the slice, weaken a test, push or merge.
- **Carried by:** the builder. It is also the skill for the [minimal first step](ADOPTION.md).

### 4.5 `code-rootcause`

- **When it triggers:** a bug lane card, or a fix round whose blocker is a defect that is not understood.
- **What it produces:** a BUILD record whose Red line is the regression test failing, plus a short `## Cause` section. The method inside: reproduce, minimise, hypothesise, test one hypothesis at a time, bisect, fix the cause rather than the symptom, add a regression test; after three failed fixes stop and question the design.
- **What it does not do:** guess, tidy around the bug, or judge the result.
- **Carried by:** the builder.

### 4.6 `code-refactor`

- **When it triggers:** a card to restructure code with the statement that behaviour stays.
- **What it produces:** a BUILD record. The method inside: characterization tests first, a check that they can fail, small mechanical steps, one kind of change per commit, no fix or change of behaviour bundled in, and four pieces of evidence that behaviour did not change.
- **What it does not do:** fix defects it finds (they go under Not done), edit an existing test, or change a public interface.
- **Carried by:** the builder.

### 4.7 `code-worktree`

- **When it triggers:** any card that names a branch and a worktree, and any read-only use of a builder's worktree.
- **What it produces:** no record of its own. Its trace is the Branch, Worktree and Commits lines of the BUILD and a worktree that is clean at handoff. The method inside: one branch and one working directory per slice, small commits staged by name, append-only history after a handoff (no amend, no rebase, no forced change), never push or merge, leave the main branch alone, clean up only when the human says.
- **What it does not do:** enforce the boundary (that is a convention), choose branch names, or remove anything on its own.
- **Carried by:** the builder; the verifier and the orchestrator use the worktree read-only.

### 4.8 `code-verdict`

- **When it triggers:** a verifier card names a BUILD record to judge.
- **What it produces:** a VERDICT record: a verdict word (`SHIP`, `FIX` or `ESCALATE`), `Build:`, `Verifier:`, Criteria in the form `- C<n>: <criterion> | claim: <...> | evidence: <command> -> "<line>"`, and Findings tagged `[blocker]` or `[note]`. The method inside: the builder's report is a list of claims to re-run, each criterion maps to a command that could fail, a blocker is anything you would not want merged as it is, and the verifier is never the builder.
- **What it does not do:** fix the code, accept quoted output as evidence, or enforce its own independence.
- **Carried by:** the verifier.

### 4.9 `code-probe`

- **When it triggers:** while writing a verdict, for inputs the builder's tests do not cover; or when a card asks "what happens if".
- **What it produces:** criteria with evidence, and findings that carry the probe command and a real output line, inside the VERDICT. The method inside: the seven families of edge case (empty, boundary, repeated, concurrent, large, malformed, wrong type), predict before running, repeat a race, leave a guard test only where the card allows a change to tests.
- **What it does not do:** edit the code under review, ever; or choose the verdict word.
- **Carried by:** the verifier.

## 5. Which skill, when two seem to fit

| Your card says | Use |
|----------------|-----|
| "Find out", "where is", "does X happen" | `code-recon` |
| "Add", "implement" | `code-build` |
| "Fix", with the cause unknown | `code-rootcause` (the scout's reproduction is your start) |
| "Rename", "extract", "move", "simplify" | `code-refactor` |
| "Review", "verify", "judge" | `code-verdict`, with `code-probe` for edge cases |
| A blocker from a verdict that is a plain missing case | `code-build` |

A card that mixes two of these is two cards. Ask the orchestrator to split it.

## 6. Checking a skill

The checker does not read skills. To test one, give it and an invented task (a small repository, a card) to a model that has not seen this project, and read what it produces with `python3 -I -B tools/code-team/codecheck.py` and with your own eyes: the checker says whether the record has the right shape; only a reader says whether the content is sound. [OPERATIONS.md](OPERATIONS.md) and the worked example in `tools/code-team/example/` show what a sound record looks like.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
