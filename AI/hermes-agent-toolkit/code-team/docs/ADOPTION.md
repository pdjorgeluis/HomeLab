# Adoption fit: should you use this?

**Abstract.** This page lets you, or your own agents, judge whether running software work through one orchestrator and three workers (scout, builder, verifier), with a human who ratifies, is worth adopting, before anything is installed. It says what the method assumes, what it costs, when it helps and when it does not, then gives a decision table (eight yes/no questions, three outcomes, two overrides) with read-only commands that answer them. Read this page alone: it is written so that nothing else is needed to say "adopt fully", "take the minimal first step" or "do not adopt", with reasons. The honest summary of the evidence is short: **no benefit has been measured**.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Reading this page changes nothing and asks you to install, create or alter nothing. The method is a proposal, never a requirement, and every name, lane and number in it is a default that you may change. If you read this page and decide against adopting, that is a good outcome, not a failure.

## How to use this page (steps for an agent)

1. Read sections 1 to 5 (about ten minutes).
2. Pick from the commands in section 6b the ones that answer your open questions and run them. Each only reads. A command you cannot vouch for as read-only stays unrun; ask instead.
3. Complete the table in section 6a, giving each question yes, no or unknown with the evidence for it. Treat unknown as no, and write that down.
4. Count the yes answers and apply the rule and the two overrides: do not adopt, minimal first step, or adopt fully.
5. Report in the format of section 6c: the outcome first, then a verdict per question, the reasons, the unknowns, and the first step if there is one.
6. Do not install anything, create any profile, board, card or worktree, and do not change any repository. The human decides what happens next.

## 1. The method in one minute

(For an agent that has read nothing else.)

- **Roles.** A human ratifies the spec and merges. An orchestrator turns a request into a spec and into self-contained cards, picks a lane and runs the gate. Three workers take one card each: a scout answers a question about the repository with sources; a builder builds one slice, test first, in its own branch and worktree; a verifier re-runs the commands and judges the build. The human reaches the workers only through the orchestrator. The roles are examples: merge or split them to suit your work.
- **Lanes.** Default chains of cards: fast (builder, verifier, gate), bug (scout, builder, verifier, gate), standard (scout, spec, then per slice builder, verifier, gate), spike (a throwaway branch, never merged), review-only (verifier, gate).
- **A chain, not siblings.** Each card has the card before it as its parent, so a verifier starts after the build exists and reads it.
- **Records.** Four short markdown files with a fixed shape: RECON (scout), BUILD (builder), VERDICT (verifier; `SHIP`, `FIX` or `ESCALATE`, one line per criterion with claim and evidence), GATE (orchestrator; it re-runs the acceptance commands itself and decides).
- **The cap.** At most two fix rounds; after the second the decision is SHIP or ESCALATE.
- **The checker.** `codecheck.py` confirms that the four record kinds have the right shape and agree with each other. It runs no command and judges nothing.
- **The parts.** Documents, four role charters (templates), templates for cards, lanes and the four records, a worked example in an invented repository, nine installable skills (two for the orchestrator, seven craft skills for the workers), a checker and an installer that only adds skills.

Details are in [METHOD.md](METHOD.md), [OPERATIONS.md](OPERATIONS.md) and [ROLES.md](ROLES.md). You do not need them to judge fit.

## 2. What this page does not prove

Read this before anything else on the page.

- **No measured benefit.** Nothing here shows that the method makes code better, faster or cheaper to produce. There is no comparison with working another way. The reasoning for why it might help is in section 4; it is reasoning, not evidence.
- **One setup.** The method comes from one person's setup and has run that way since late October 2026. That is an account of what happened. It says nothing about a project, a language, a team or a model that differs from it, and it carries no counts or comparisons.
- **Tested on Hermes only.** The checker, the installer and the privacy scanner come with offline tests that keep clear of your home folder. The method itself has had little testing. Two small live runs happened in the author's own setup (2026-12-14), both on invented one-function repositories: a bug lane of scout, builder, verifier and gate, with each worker on its own card, in a `dir:` workspace, chained by `--parent`. In the first, the author's own coordinating agent filed the cards and acted as the gate by re-running the commands; in the second, a lead agent filed the chain and wrote the gate record, with the author's own lead instructions, not the two orchestrator skills published here. The workers used the seven craft skills published here, copied by hand, but the author's own profiles, not the neutral charters. Each run took about five minutes or less and wrote records that `codecheck.py` accepted (three in the first run, four in the second, because only the second wrote a gate record), and both shipped at fix round 0. A fix round, an ESCALATE, a larger task and the cost per session were not tried. Two runs are not evidence of benefit. Other tools follow their vendors' documented conventions and are untested ([TARGETS.md](TARGETS.md)).
- **Commands come from documentation.** Every Hermes command named here was read from `--help` text or from the Hermes documentation ([GROUNDS.md](GROUNDS.md)). The commands that create, change or delete anything were not run. Treat them as untested on your system until you have tried them on something you can afford to lose.
- **Documents and skills do not enforce.** A charter, a skill or a card is text that a model reads. The checker confirms shape only. [METHOD.md](METHOD.md) section 10 separates what stock Hermes enforces from what is only a convention that a person keeps by reading.
- **A passing record is not a true record.** A verdict that is well formed and false passes the checker, and a fixture shows it.

## 3. What the method assumes

| # | Assumption | Why it is needed | How to check | If it is false |
|---|------------|------------------|--------------|----------------|
| 1 | A repository under git, with a command that runs its tests and shows pass or fail | The builder's red-green evidence, the verifier's re-run and the gate all rest on commands | `git rev-parse --is-inside-work-tree`; ask for the test command | No command, no evidence: a criterion with evidence `none` cannot ship. Do not adopt |
| 2 | Work you can split into slices that each end in such a command | One card, one worktree, one verdict | Ask; read the last few changes | One large unsplittable change makes every card big. Use the minimal first step or do not adopt |
| 3 | A human who reads verdicts and gates, ratifies the spec and merges | The gate is a person reading; nothing else holds it | Ask | With no reader there is no gate. Do not adopt |
| 4 | Stock Hermes with profiles, the task board and a gateway that starts cards | The roles are profiles and the cards are board tasks (GROUNDS KB1, KB23, PR1) | `hermes profile list`, `hermes kanban boards list`, `hermes gateway status` | With one profile and no board you can still use the build habits and the templates by hand (section 7) |
| 5 | One machine hosting the board | Hermes says "Kanban is deliberately single-host." (GROUNDS KB21) | Ask where the agents run | A board cannot span hosts; use one board per host |
| 6 | A model allowance that can absorb extra sessions | Each card is a worker session of its own (GROUNDS KB37) | Ask about plan, caps and how often limits are hit | Near a cap, more cards make things worse |
| 7 | Someone keeps the lanes, charters and skills current | They drift away from the repository and its tools | Ask | A stale charter is worse than none |

## 4. What it costs

These costs are reasoned from how the pieces work. They are not measurements, and the sizes are illustrations.

| Cost | Where it comes from | How to watch it |
|------|--------------------|------------------|
| More cards and more sessions | A slice becomes a builder card, a verifier card and a gate (a bug adds a scout). Each card is a worker with its own identity (GROUNDS KB37). A fix round adds three more. How layered work multiplies sessions and tokens is reasoned on the `delegation` page of this toolkit (`AI/hermes-agent-toolkit/delegation`), which this page does not restate | Compare the sessions a change used before and after |
| Slower than one agent, by design | A chain is a line: the verifier waits for the build, the gate waits for the verifier. The human's time is the other cost | Time from request to merged change for your last few changes |
| More profiles to create and keep | Up to four profiles, each with its own configuration, environment file and skills (GROUNDS PR1) | Count profiles you would not otherwise have; remove one you do not use |
| Skill and charter upkeep | The nine skills, the charters and the lanes describe your tools and habits, and go stale when those change | The "last read" date you keep on each |
| The human's reading | Every GATE and every escalation is read by a person | Pages per week against the time you will give |
| The false comfort of a passing checker | A record that passes `codecheck.py` is well formed, not true | The question "did anyone run the command?" |
| Fix rounds that do not converge | Two rounds that fail usually mean the slice or the spec is wrong; the cap hands that to the human | How many slices end in ESCALATE |

## 5. When it helps, and when it does not

### Where it may help

| Situation | Why it may help |
|-----------|----------------|
| A change whose mistakes are costly or slow to find | A second reader runs the commands before it ships, and the gate runs them again |
| Work that splits into slices with clear pass-or-fail commands | Each slice is small, in its own worktree, with its evidence next to its claim |
| A human who wants to read a short record rather than a long transcript | The records are short and have a fixed shape |
| Work that outlives a session | Cards and records are on the board and in files, not in a chat |
| Repeated kinds of change | A lane and a card template are written once and reused |

### Should you adopt this? Maybe not.

Do not adopt, or take only the smallest piece, when:

- **It is a solo agent on a small script.** One agent that tests as it goes costs less than four profiles and a chain, and the second reader adds little to a hundred lines.
- **The code is throwaway.** If you will delete it tomorrow, a verdict and a gate are paper.
- **There are no tests to run.** Without a command that shows pass or fail, a verifier can only write `evidence: none`, and that cannot ship. Write the tests first, or do not adopt.
- **Nobody will read a verdict.** If no human reads the GATE records, the gate is empty and the method turns into paperwork.
- **Speed matters more than care**, or most of your changes are one-line edits you would make yourself in a minute.
- **You cannot give agents write access to a repository anyway.** If agents only read and you make every change, a verifier and a gate add little.
- **You will not keep it up.** Charters and skills that nobody maintains drift away from the repository.

If several of these are true, the honest answer is "do not adopt".

## 6. The decision table and the read-only inspection list

### 6a. The table: eight yes/no questions

Answer from what you can see for yourself. Where you cannot see it, put the question to the human; if that also fails, write "unknown" and count it as a no.

| # | Question | Observe or ask |
|---|----------|----------------|
| 1 | Is the work in a git repository with a command that runs its tests and shows pass or fail? | `git rev-parse --is-inside-work-tree`; ask for the test command |
| 2 | Can the work be split into slices that each end in a command showing pass or fail? | Ask; read the last few changes |
| 3 | Will a human read verdicts and gates, ratify specs and merge, within a day or two? | Ask |
| 4 | Is there more than one agent profile (or will there be), a shared board and a gateway running to start cards? | `hermes profile list`, `hermes kanban boards list`, `hermes gateway status` |
| 5 | Is slower-by-design acceptable (three or four cards per slice)? | Ask |
| 6 | Would a wrong or untested change cost something real (hours, data, a broken release), and is the work more than one-line edits? | Ask; `hermes kanban list --status done` shows what kind of work the board already carries |
| 7 | Can your model allowance absorb several sessions per slice? | Ask |
| 8 | Will someone keep the lanes, charters and skills current? | Ask |

**Recommendation.** Count the yes answers.

| Yes answers | Outcome | What it means |
|-------------|---------|---------------|
| 0 to 3 | **Do not adopt** | Skip the whole method: its costs outweigh its gains for you. A single template, or one habit such as re-running a check yourself, can still be borrowed alone |
| 4 to 6 | **Minimal first step** | The build skill and the verdict template, with one agent (section 7). Answer the table again after a few real changes |
| 7 or 8 | **Adopt fully, one step at a time** | A fair fit. Climb the ladder in section 8, and stop at any rung that has not earned its cost |

**Overrides.**

1. If question 1 or question 3 is **no**, the outcome is **do not adopt**, whatever the count. With no command that shows pass or fail, or no one to read, the method has no job to do.
2. If question 4 is **no**, the outcome is **at most the minimal first step**, whatever the count. Without a second profile and a board there is nowhere to hand a card, but the build habits and the verdict template work with one agent and a person.

These thresholds are defaults. A person may weigh the questions differently (for instance, treating question 6 as decisive). If so, use theirs and say that you did.

### 6b. The read-only inspection list

Every command in this list only reads: none of them makes, assigns, links, comments on, finishes, blocks, archives or removes anything, and none writes a file in your setup. Each Hermes command was checked against its `--help` text (GROUNDS section "Commands"). Except `hermes --version`, they were not run while writing this page, because they print the setup of whoever runs them; `--help` was read instead. Run them as the human or with the human's say-so.

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `hermes --version` | The Hermes version | currency |
| `hermes profile list` | The profiles that exist | 4 |
| `hermes kanban boards list` | The boards and their card counts | 4 |
| `hermes kanban assignees` | Profiles known to the board and their card counts | 4 |
| `hermes kanban stats` | Cards per status and per assignee on the current board | 4, 6 |
| `hermes kanban list --status done` | Recent finished cards; add `--json` for machine-readable output | 6 |
| `hermes kanban show <card-id>` | One card in full: body, comments, events | 6 |
| `hermes gateway status` | Whether a gateway is running (it hosts the dispatcher) | 4 |
| `hermes skills list` | Which skills exist, so you can predict a name collision with the `code-` names | (install risk) |
| `hermes -p <profile> tools list` | The tools enabled for one profile | 4 |
| `hermes config get approvals.mode` | One setting: how Hermes treats dangerous commands now | context |
| `git rev-parse --is-inside-work-tree` | `true` inside a git repository | 1 |
| `git status --short` | Prints nothing when the working tree is clean | 1 |
| `git worktree list` | The worktrees a repository already has | context |
| `python3 --version`, `git --version` | Whether the tools run | (prerequisite) |

Notes. The Hermes commands read your real setup, so what they print can contain names and card titles: keep their output in your report to what the answer needs. `hermes config get approvals.mode` reads one named setting; never use `--raw` with it (`--help`: "Print credential values unmasked"), and do not use `hermes config show`, which prints the whole configuration. The key name `approvals.mode` comes from the Security page (GROUNDS SE3); whether it is set in your configuration was not checked, and if it is not, write "not set". The git commands were run once, on a scratch repository (GROUNDS CM15).

What you cannot observe, you ask. Questions for the human, in plain words:

- Question 1: "What command runs the tests, and does it print a clear pass or fail?"
- Question 3: "When an agent has written a verdict and a gate, will you read them before anything is merged, and can you answer an escalation within a day or two?"
- Question 5: "Is it acceptable that one change takes three or four cards instead of one session?"
- Question 7: "How often do you reach a usage limit today?"
- Question 8: "Who will update the lanes and charters when your tools change?"

### 6c. The report to write

1. **Outcome:** `do not adopt`, `minimal first step` or `adopt fully`, and the rule that produced it, including any override.
2. **A verdict per question**, one line each: number, yes / no / unknown, and the evidence (the command, or "asked").
3. **The count** of yes answers.
4. **Reasons:** a few sentences that name the questions which decided it.
5. **Unknowns:** what you could not see, with the single question that would settle each.
6. **Unless the outcome is "do not adopt":** the first step, its effects, its undo and its risks (section 7 or 8).
7. **One honest sentence:** this is a heuristic; nothing here measures the benefit; the method was tested on Hermes only.

### 6d. Three worked judgments (invented setups)

**Setup A.** One person writes a small command-line script, with no tests, using one agent. Answers: 1 no (no test command), 2 no, 3 yes, 4 no, 5 yes, 6 no, 7 yes, 8 no. Count: 3 yes, and question 1 is no. **Do not adopt.** Reasons: nothing can show pass or fail, and the script is small. Write a test or two; that costs nothing and helps more than any role.

**Setup B.** A service with a good test suite, one agent doing the work, and a human who reads what it writes. A second profile is not set up and there is no board. Answers: 1 yes, 2 yes, 3 yes, 4 no, 5 yes, 6 yes, 7 yes, 8 yes. Count: 7 yes. Override 2 applies (question 4 is no): **at most the minimal first step.** Reasons: the work and the reader are there, but there is nowhere to hand a card. Start with the build skill and the verdict template; answer again when a second profile and a board exist.

**Setup C.** Four profiles on a dedicated board, a repository with tests, slices that end in a command, a human who reads gates within a day, a model plan with room, and someone who keeps the charters. Answers: 1 to 8 all yes. **Adopt fully, one step at a time** (section 8). Reasons: every assumption holds and the work is the kind the structure is aimed at. Do not install everything on the first day.

## 7. The minimal first step

**Adopt only the `code-build` skill and the verdict template, with one agent.** Nothing else.

What you do:

1. In the repository, decide the test command and write it down.
2. Give your one agent the `code-build` skill by copying its folder from `tools/code-team/skills/code-build/` into that agent's skills folder by hand (do not run the installer for this step; it places all nine skills).
3. Copy `tools/code-team/templates/build.md` and `tools/code-team/templates/verdict.md` somewhere the agent and you can find them.
4. Tell the agent: for each change, write a failing test first, make it pass, run the full suite, and write a BUILD record; then run `python3 -I -B tools/code-team/codecheck.py <the record>` and fix every FAIL line.
5. You, or a fresh session you start by hand with only the BUILD record and the card, act as verifier: run the commands yourself, fill the VERDICT template, check it with the same command. The one agent never judges its own build; rule V6 compares labels, so it will not notice if you cheat. Commit the records with the change.

| | |
|---|---|
| **What changes** | A skill folder, two copied templates and one instruction for one agent. No Hermes configuration, no new profile, no board, no card, no credential. |
| **How to undo** | Delete the skill folder and the copied files and remove the instruction. Nothing else was touched. |
| **What could break** | Nothing in Hermes. The risks are human: a verdict nobody reads; false comfort from a passing checker (it reads shape only); friction that makes the agent or you skip the step; and a record with a secret in it (rule S1 flags lines shaped like a secret, but cannot catch every one). |

After about five real changes, answer the table in section 6a again with what you saw. If the answers moved toward "do not adopt", stop here; that is a good result.

## 8. The ladder

Each rung says what it changes, how to undo it and what could break. Climb one at a time and run real work through it before the next. All numbers (such as "five changes") are defaults. A rung is worth keeping only if it earned its cost.

| Rung | Adds | Changes | Undo | Risk |
|------|------|---------|------|------|
| 0. Assess | No new part; this page and its table only | No file or setting | No undo is needed | No risk beyond a wrong answer |
| 1. **Minimal first step** | The build skill, BUILD and VERDICT templates, one agent, the human as verifier (section 7) | A skill folder, two files, one instruction | Delete them | A verdict nobody reads; false comfort |
| 2. A records folder and the checker | A folder of records under git; run `codecheck.py --dir` before reading | More files in your repository | Delete the folder | A secret pasted into a record; records nobody opens |
| 3. The nine skills | Install the skills with the installer, so agents load the method on their own (trial on a scratch prefix first, section 9) | Skill folders in the skills folder of the target, and a manifest | `python3 -I -B install.py --target hermes --uninstall` | A name collision (the installer then uses `<name>-alt`); an existing agent that loads a skill and behaves differently; skills that go stale |
| 4. An independent verifier | A second profile that takes verifier cards; the human or you write cards by hand from `card-body.md` | One profile; more waiting | Delete the profile | Two profiles that share one model and one blind spot; a verdict by habit |
| 5. A board, an orchestrator and the fast lane | A dedicated board; an orchestrator profile with the board tools; the fast lane (builder, verifier, gate) | A board and its cards; a profile; the orchestrator's tool configuration | Archive the board; delete the profile; disable the board tools for it | Cards that wait because no gateway is running; extra model usage; the new profile inherits model keys from the profile that created it; a card that names no worktree |
| 6. The scout and the bug lane | A scout profile; RECON records; the bug lane | One more profile | Delete the profile | A scout report taken as proof; findings without sources |
| 7. The standard lane and spec ratification | A written spec that the human ratifies before any builder card; per-slice chains; one worktree per builder | More documents; more waiting | Go back to the fast lane | A spec nobody reads; slices that depend on each other run in parallel |
| 8. Tuning | Merge or split roles ([ROLES.md](ROLES.md)), change lanes, restrict toolsets of a profile | Profile and lane configuration | Restore the previous configuration | A restriction that blocks a step the method needs (METHOD section 10) |

Commands for rungs 4 to 6 are in [OPERATIONS.md](OPERATIONS.md), each with its `--help` line in [GROUNDS.md](GROUNDS.md). They were not run while writing this page.

## 9. How to adopt without touching existing profiles

What the installer does, and does not do:

- It adds the skill folders it finds, each with one `SKILL.md`, and one manifest file that lists what it wrote. It never edits a configuration, a service, a hook, an existing profile, an instruction file or a board, and it creates no profile, board or card.
- Should a different skill already carry the name, the installer leaves it and writes this one as `<name>-alt`; a copy you edited after installing is handled likewise.
- A dry run (`--dry-run`) shows the plan and leaves the disk untouched. `--uninstall` deletes only manifest entries, and spares a file you edited unless `--yes` is added.
- Without `--prefix` it writes under your real home folder, to Hermes's default skills location ("All skills live in ~/.hermes/skills/", GROUNDS SL1). That folder belongs to your default profile.

How to keep your existing profiles safe:

- **Try the installer on a scratch prefix first**: `python3 -I -B install.py --target hermes --prefix <scratch-folder> --dry-run`, then without `--dry-run`. Look at what it wrote. Then delete the scratch folder. See [INSTALL.md](INSTALL.md).
- **Keep the skills out of the profiles you already use.** A skill is advice that an agent may load. Copy the skill folders by hand into the skills folder of the new profiles only. A named profile has its own home (GROUNDS PR1); copying into its skills folder is untested.
- **Create new profiles; do not clone old ones.** `hermes profile create <name>` makes a fresh profile that, per the documentation, "gets the current agent's API keys (bot tokens and allowlists left out) and model" (GROUNDS PR7). `--clone` goes further and copies `config.yaml`, `.env`, `SOUL.md` and skills (GROUNDS PR8, CM4): do not clone a profile that holds other credentials.
- **Do not use `hermes profile use`.** It sets the sticky default profile for later commands (GROUNDS CM3), which would change which profile your ordinary `hermes` commands act on.
- **Use a dedicated board.** Hermes presents boards as a way to "separate unrelated streams of work — one per project, repo, or domain" (GROUNDS KB16), and its workers see only their own board (GROUNDS KB17). Your existing board is untouched.
- **Give the orchestrator its own profile**, so that you do not change the tool configuration of an existing one. `hermes -p <profile> tools enable kanban` changes the configuration of the profile it names (GROUNDS KB22, CM9).
- **Harden only the new profiles.** Any setting for command approvals, deny rules or isolated backends goes in the new profiles' own configuration; do not change the existing ones.
- **Remember a profile is not a sandbox.** A new profile can reach anything your user account can (GROUNDS PR2, PR3). The method adds a discipline, not isolation.
- **Your instructions win.** The skills and charters are advice. If one conflicts with a rule you already have, follow yours and say so.
- **Rollback.** Uninstall the skills, archive the dedicated board, delete the new profiles, remove the worktrees with git, delete the records folder if you want to. Each step and its `--help` line is in [OPERATIONS.md](OPERATIONS.md).

## 10. Alternatives

| Alternative | When it is the better choice |
|-------------|------------------------------|
| **Do nothing** | The work is small, throwaway or rarely changed. A good outcome of this page |
| **One agent with the build skills alone** | You want test-first habits and a record without the machinery. This is the minimal first step (section 7) |
| **The verifier alone, as a reviewer** | You already have changes made by a person or another tool and want a second reader to re-run the commands: the review-only lane (verifier, gate) |
| **Hermes's own subagents** | The result belongs in one session's context and no other agent or person needs to pick it up. Hermes advises: "Use delegate_task when the result belongs in the parent's own context, the work can end with the session" (GROUNDS KB36) |
| **`delegation`** | Your problem is handing cards between agents in general, not code. It is a related page of this toolkit |
| **`change-protocol`** | You want one change, one commit, one dated changelog entry and one rollback runbook, for a setup that is not a team of agents |
| **Containment from Hermes's own documented controls** | You need a boundary that holds: an isolated terminal backend with restricted credentials, deny rules for shell commands (GROUNDS SE6), and operating-system file permissions. Hermes says of its own deny rules: "For containment, use OS permissions and an isolated backend with appropriately restricted mounts, credentials, and network access." (GROUNDS SE11) |

## 11. Honest limits

- **Tested on Hermes only.** See section 2. The checker, the installer and the privacy scanner have unit tests; the method is not driven by any test.
- **No measured benefit.** You are encouraged to measure: time from request to merged change, how often a verdict was FIX, how often a gate disagreed with a verdict, how many slices ended in ESCALATE, and what the human's reading cost.
- **The checker proves shape.** It checks that fields and sections exist and agree with each other. It never runs a command, judges one or proves that a quoted output line is real. It cannot see the board.
- **The Hermes commands are from `--help` and the documentation** and the ones that change anything were not run. Hermes changes; this page was written against v0.22.6 on 2026-12-13, so check the installed `--help` before you rely on a flag. Where this page names a flag, it is one that the installed `--help` shows.
- **Documents do not enforce.** A gate holds because a person reads the records. Whether stock Hermes can enforce a read-only scout, a worktree boundary or a ban on push is set out in [METHOD.md](METHOD.md) section 10: for most of them, the documentation shows no such control, and the method treats them as conventions.
- **The numbers are defaults.** The five lanes, the cap of two fix rounds, the trivial self-build test, "about five changes" and the 0-3, 4-6 and 7-8 thresholds. Change any of them.
- **The decision table is a rule of thumb.** Every question counts the same in it, and a person may fairly rank them otherwise.
- **Two skills with one name.** The `-alt` copy keeps `name: <original name>` in its first lines, and nobody tried what Hermes does when two folders claim one name.
- **Worktrees.** The method names a branch and a worktree on each builder card. Hermes has its own `worktree` workspace kind; whether it suits your repository was not tested here.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
