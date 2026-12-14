# Roles

**Abstract.** The method uses four role charters (orchestrator, scout, builder, verifier), one human who ratifies and who is not a charter, and a rule for merging or splitting the roles to fit your work. A charter is a job description for a profile: its purpose, what it may read, what it may change (for a worker always "only what the card lists"), what it never does, what its cards must contain, which record it produces and who it hands off to. The four charters are templates in `tools/code-team/templates/roles/`; you copy them, fill in your repository's details and put them into the instructions of the profiles that take the roles. A charter is text a model reads. It guides; it enforces nothing.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Why the roles exist is in [METHOD.md](METHOD.md); how to create the profiles is in [OPERATIONS.md](OPERATIONS.md); whether to use roles at all is [ADOPTION.md](ADOPTION.md).

## 1. The four charters

| Charter file | Role | Purpose in one line | Produces | Hands off to |
|--------------|------|---------------------|----------|--------------|
| [`orchestrator.md`](../tools/code-team/templates/roles/orchestrator.md) | Orchestrator | Turns a request into a ratified spec and self-contained cards, picks the lane, runs the gate; writes no product code while leading | GATE | Workers (cards), the human (spec, escalation, merge) |
| [`scout.md`](../tools/code-team/templates/roles/scout.md) | Scout | Answers one question about the repository with sources and unknowns; changes nothing | RECON | The orchestrator |
| [`builder.md`](../tools/code-team/templates/roles/builder.md) | Builder | Builds one slice, test first, in its own branch and worktree; never pushes | BUILD | The orchestrator |
| [`verifier.md`](../tools/code-team/templates/roles/verifier.md) | Verifier | Re-runs the commands and judges the build independently; fixes nothing | VERDICT | The orchestrator |

The human is a person, not a profile, so there is no charter. The human ratifies the spec, reads every GATE that ships or escalates, merges and pushes, and answers the questions the orchestrator escalates.

Each charter has the same sections, so that a card and a charter can be read side by side:

1. **Purpose.**
2. **You may read.**
3. **You may change.** For a worker, always: only what the card lists. The orchestrator may change cards and its own records, and nothing else except under the trivial self-build test.
4. **You never.**
5. **Your cards must contain.** The fields of [`card-body.md`](../tools/code-team/templates/card-body.md).
6. **The record you produce.**
7. **You hand off to.**

The charters speak to the role in the second person ("you read the card; you change only the paths it lists"). They carry no name, voice or character, and they say nothing about who the role "is". Keep yours that way: a charter that grows a character gives a model something to act out instead of a job to do.

## 2. How to use a charter

1. Copy the file. Fill every `<...>`: the repository path, the board name, the records folder, the test command, the branch naming, the files nobody touches.
2. Put the filled charter in the instructions of the profile that takes the role. For Hermes, a profile's instruction file is its own; Hermes says of that file that it "can guide the model, but it does not enforce a workspace boundary." (GROUNDS PR5.) Nothing in a charter limits what a profile can reach; that is set by the profile's settings and by the operating system (METHOD section 10).
3. Give the profile a short description when you create it, so that routing can tell it apart: Hermes says to pass it "so the orchestrator knows what it's good at" (GROUNDS PR11).
4. Read the charter again each time a card goes wrong. A worker that stepped outside its charter is a sign that the charter or the card template needs a fix.

## 3. Merging roles

The four roles are examples. A small project does not need four profiles.

| Situation | A reasonable shape |
|-----------|--------------------|
| One person, one repository, small changes | The human, **one agent** that builds, and a **second profile** only for the verdict. The human acts as orchestrator and writes the cards by hand |
| A few repositories, regular work | An orchestrator, **one builder** that also scouts (a bug lane starts with a RECON the builder writes first), and a verifier |
| Several people, several repositories | One orchestrator, a scout, as many builders as there are independent slices at once, and a verifier per area |

Merge by joining the "may read" and "may change" lists and keeping every "never" of each charter. Three limits hold however you merge:

- **Never merge the verifier with the builder.** The whole value of a verdict is that the one who judges did not write the work. Rule V6 compares two labels; make them two different profiles, and a different model where you can.
- **Never merge the orchestrator with a builder.** The orchestrator's value is that it reads the work before it ships. A leader that also builds has nobody checking it. The trivial self-build test (METHOD section 8) is the only exception.
- **A scout that fixes is a builder.** If you merge them, the RECON is written first and committed to nothing; the build begins under the builder's charter.

Where two roles share a profile, the card still names one role and one record. The role is in the card, not in the profile.

## 4. Splitting roles

Split a role when one of these is true:

| Role | Split when | Into |
|------|-----------|------|
| Builder | Two slices that touch different areas could run at once and the languages or tools differ | One builder per area, each with its own worktree and its own list of paths |
| Verifier | A kind of check needs different tools or a different eye (security review, performance, accessibility) | A verifier per kind, each judging the same build; the gate reads each verdict |
| Scout | The repository is large, or the question spans several repositories | A scout per repository; the orchestrator joins their findings |
| Orchestrator | The work is so large that routing is a job in itself | One orchestrator per project or per lane, each with its own board |

When you split, copy the charter, rename it, narrow the lists and keep the sections. Update the card template so that the new role's cards carry what it needs.

## 5. A test for any shape

For any arrangement of roles, ask:

1. Does somebody other than the author of each change see it before it ships, and run its commands?
2. Does each worker know, from its card alone, what it may change?
3. Does one person, the orchestrator, decide what is done, and does the human decide what ships?
4. Is the number of fix rounds counted, and capped?

If any answer is no, the shape lacks a control that the method relies on. Whether a shape is worth its cost is a question for [ADOPTION.md](ADOPTION.md).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
