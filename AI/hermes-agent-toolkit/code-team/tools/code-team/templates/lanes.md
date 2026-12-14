# Lanes (template)

A lane is a default chain of cards for one kind of request. The five below are examples. Copy this file, change the names, the chains and the rules to suit your work, and give it to the orchestrator. Every chain ends in a gate, and every gate follows a verifier: nothing ships on a builder's word.

A chain is a line, not a fan: each card has the card before it as its parent, so its worker reads the result of the one before. Builder and verifier are never siblings.

| Lane | Chain, in order | Pick it when |
|------|-----------------|--------------|
| fast | builder, verifier, gate | One slice. The files are known, a command shows pass or fail, and one revert undoes the change. |
| bug | scout, builder, verifier, gate | Something is wrong and the cause is not known. The scout finds where; the builder's first test reproduces the bug (red) before the fix. |
| standard | scout, spec (the human ratifies), then for each slice: builder, verifier, gate | New behaviour or a change across several files. The slices are ordered; each is judged before the next starts. |
| spike | scout, builder on a throwaway branch, verifier, gate | A question that only running code can answer. The branch is never merged; a SHIP gate accepts the finding and the human decides what to build next. |
| review-only | verifier, gate | A change already exists (written by a person or by something outside the team). Someone writes its BUILD record from the real commands and results, naming the author as `Builder:`; the verifier re-runs them. |

## Rules that hold in every lane

- **The records.** The scout writes RECON, the builder BUILD, the verifier VERDICT, the orchestrator GATE. Check each with `python3 -I -B <code-team folder>/tools/code-team/codecheck.py <file>`; check a whole folder, with the chain, using `--dir <folder>`.
- **The gate.** The orchestrator re-runs the acceptance commands itself and records what they printed. Then it decides: SHIP, FIX or ESCALATE.
- **FIX** means a new builder card, a new verifier card and a new gate, each the child of the one before. At most two fix rounds; at round 2 the decision is SHIP or ESCALATE.
- **ESCALATE** hands the open question to the human with the evidence. No further card is made until the human answers.
- **Trivial self-build.** The orchestrator may make a change itself only if it touches one file, changes no behaviour and needs no new test. Anything else goes to a builder.

## Your lanes

| Lane | Chain | Pick it when | Changes from the default |
|------|-------|--------------|--------------------------|
| <name> | <chain> | <when> | <what you changed and why> |
