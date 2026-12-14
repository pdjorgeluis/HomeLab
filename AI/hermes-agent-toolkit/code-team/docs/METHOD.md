# The method

**Abstract.** Software work runs through one orchestrator and three workers: a scout who finds out, a builder who builds one slice, a verifier who judges it. A human ratifies the spec and merges. Work moves as a chain of cards in a fixed order for each lane (fast, bug, standard, spike, review-only), each worker leaves one short record (RECON, BUILD, VERDICT), and the orchestrator ends with a GATE record in which it re-runs the acceptance commands itself and decides: ship, fix or escalate, with at most two fix rounds. A checker confirms that the records have the right shape; it cannot confirm that anything in them is true. Most of the method is a convention that a person keeps by reading; section 10 separates it from what stock Hermes enforces.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Whether to adopt any of it is [ADOPTION.md](ADOPTION.md). How to set it up on Hermes is [OPERATIONS.md](OPERATIONS.md). The charters are in [ROLES.md](ROLES.md).

## 1. The idea

One agent that plans, writes, tests and approves its own code has nobody checking it. The method splits those jobs so that a second reader sees the work before it ships, and so that every claim of "it works" comes with a command and a line of its output.

Three habits carry most of the weight:

- **Claim and evidence are written apart.** The builder says what it did; the verifier says what the commands print when the verifier runs them; the orchestrator runs them once more.
- **One slice, one card, one worktree.** A card is small enough to finish in one session and carries all it needs.
- **A short, fixed record per step.** Four record kinds, each a small markdown file with a fixed shape, so that a person can read a whole change in a few minutes.

Everything here is a default. Change the lanes, the cap, the names; the page claims no measured benefit.

## 2. Roles, and who may talk to whom

| Role | Does | Produces | Never |
|------|------|----------|-------|
| Human | Ratifies the spec, reads GATE records, merges and pushes, answers escalations | Decisions | Is not a profile and has no charter |
| Orchestrator | Writes the spec and the cards, picks the lane, runs the gate | GATE | Writes product code while leading (except the trivial self-build, section 8); pushes; ratifies its own spec |
| Scout | Answers one question about the repository, with sources | RECON | Changes a file, fixes, gives a verdict word |
| Builder | Builds one slice, test first, in its own branch and worktree | BUILD | Pushes, weakens a test, judges its own work |
| Verifier | Re-runs the commands and judges the build | VERDICT | Is the builder; fixes the code under review; accepts quoted output as evidence |

Who may talk to whom:

- The human talks to the orchestrator only. The workers never address the human; an open question goes back to the orchestrator as a blocked card or in the record.
- The orchestrator talks to workers through cards, and reads what they hand back.
- Workers do not talk to each other. A worker reads the result of its parent card (a builder reads the scout's RECON; a verifier reads the builder's BUILD) because the board carries it forward, not because they exchange messages.

Charters for each role, as templates, are in [ROLES.md](ROLES.md). A charter is a job description: it names no one and gives the role no character.

## 3. The lanes

A lane is a default chain of cards for one kind of request. These five are examples. The template [`lanes.md`](../tools/code-team/templates/lanes.md) is the file to copy and change.

| Lane | Chain, in order | Pick it when |
|------|-----------------|--------------|
| fast | builder, verifier, gate | One slice; files known; a command shows pass or fail; one revert undoes it |
| bug | scout, builder, verifier, gate | Something is wrong and the cause is unknown; the builder's first test reproduces the bug |
| standard | scout, spec (human ratifies), then per slice builder, verifier, gate | New behaviour or a change across files |
| spike | scout, builder on a throwaway branch, verifier, gate | A question only running code answers; the branch is never merged |
| review-only | verifier, gate | A change already exists; its BUILD record is written from the real commands and results, naming the author as `Builder:` |

Choosing: when two lanes fit, take the one with more checks. A lane with a gate at the end is the common thread: nothing ships without a verifier's verdict and the orchestrator's own re-run.

## 4. A chain, not siblings

Each card in a lane has the card before it as its parent. Hermes documents the parent link as more than ordering: it is "the context handoff channel from a completed card to a new one" (GROUNDS KB10). A card whose parents are not done waits: "The dispatcher promotes todo → ready when all parents are done." (GROUNDS KB9.)

Why a chain and not siblings: a verifier created beside its builder starts at the same time, with no build to judge. A scout and a builder side by side means the builder works without the answer. The chain makes the order a fact of the board instead of a hope. Independent slices (that touch different files) may run as separate chains in separate worktrees at the same time; slices that depend on each other are one chain.

Completed cards are not reopened: "Completed cards are immutable history — their context flows forward through the parent link." (GROUNDS KB11.) A fix is therefore a new card, child of the gate that asked for it (section 7).

## 5. The worktree convention

Each builder card has its own branch and its own git worktree, so two builders never overwrite each other and the main checkout is never touched while work is open. A worktree is a second working directory for the same repository; git creates it with `git worktree add` (GROUNDS CM15, GW2).

- The card names the branch and the worktree path. The builder works only there.
- The verifier reads the same worktree (read-only by convention) and re-runs the commands there.
- The orchestrator re-runs the gate's commands there too.
- Nothing is pushed by a worker. The human pushes or merges after a SHIP gate.
- After the work is closed, remove the worktree with git.

Hermes offers card workspace kinds that fit this (section 10, items 1): scratch, `dir:<path>` and `worktree`. Which to use is a choice, and whether Hermes's own `worktree` kind suits your repository was not tested here; a worktree you create with git and name in the card, together with `--workspace dir:<absolute path>`, uses only documented parts.

## 6. The four records

Each record is a small markdown file named `YYYY-MM-DD-<slug>-<KIND>.md` (`-RECON.md`, `-BUILD.md`, `-VERDICT.md`, `-GATE.md`); a fix round adds `-fix1` or `-fix2` before the kind. The checker `tools/code-team/codecheck.py` decides the kind from that suffix, or from `--as recon|build|verdict|gate`. Templates, unfilled on purpose: `tools/code-team/templates/recon.md`, `build.md`, `verdict.md`, `gate.md`. A worked example, invented, is in `tools/code-team/example/`.

The checker's rules, all of them shape rules:

**RECON (scout)**

| Rule | Requires |
|------|----------|
| R1 | First line `# RECON` plus a title |
| R2 | A line `Question:` with a value |
| R3 | A line `Files changed: none` |
| R4 | Headings (any level, any case): Findings, Commands run, Unknowns |
| R5 | Under Findings at least one list item, and every item ends with a source in square brackets: a `path:line`, a command followed by `->`, or a URL |

A scout report has no verdict word. It reports findings with sources and unknowns; it never fixes or decides.

**BUILD (builder)**

| Rule | Requires |
|------|----------|
| B1 | First line `# BUILD` plus a title |
| B2 | Lines `Slice:`, `Builder:`, `Branch:`, `Worktree:`, each with a value |
| B3 | Headings Tests, Commits, Not done |
| B4 | Under Tests the lines `Red:`, `Green:` and `Full suite:`, each a command, `->` and a quoted result |
| B5 | Under Commits an item with a 7 to 40 character hexadecimal commit id, and a line `Pushed: no` |
| B6 | A line `Weakened tests: none` |

**VERDICT (verifier)**

| Rule | Requires |
|------|----------|
| V1 | First line `# VERDICT` plus a title |
| V2 | A line `Verdict:` that is exactly `SHIP`, `FIX` or `ESCALATE` |
| V3 | A line `Build:` naming a file that ends `-BUILD.md`, and a line `Verifier:` with a value; with `--dir`, the BUILD file must be in the checked set |
| V4 | A Criteria heading whose items each have the form `- C<n>: <criterion> \| claim: <what the builder said> \| evidence: <command> -> "<a line of the real output>"` (or `evidence: none`) |
| V5 | SHIP: no criterion has evidence `none` and no Findings item is tagged `[blocker]`. FIX: a Findings heading with at least one `[blocker]` item |
| V6 | With the BUILD record in the checked set, the `Verifier:` value differs from the `Builder:` value |

**GATE (orchestrator)**

| Rule | Requires |
|------|----------|
| G1 | First line `# GATE` plus a title |
| G2 | A line `Decision:` that is exactly `SHIP`, `FIX` or `ESCALATE` |
| G3 | A line `Verdict:` naming a file that ends `-VERDICT.md`; with `--dir`, it must be in the checked set |
| G4 | A line `Fix round:` that is 0, 1 or 2: the number of fix rounds already used |
| G5 | `Decision: FIX` needs `Fix round:` below 2; at 2 the decision is SHIP or ESCALATE |
| G6 | A Re-run heading with at least one item `<command> -> "<output line>"` |
| G7 | With the VERDICT in the checked set, `Decision: SHIP` needs `Verdict: SHIP` in it |

**Shared**

| Rule | Requires |
|------|----------|
| S1 | No line shaped like a secret: a private-key header, `Bearer ` followed by 16 or more characters, or `password`, `token`, `secret` or `api_key` followed by `=` or `:` and 12 or more characters that are not a `$VARIABLE` or a `<placeholder>` |

**What the checker cannot know.** It reads text. It cannot know that a quoted output line is real, that a claim is true, that the verifier ran anything, or that two names are two different agents (V6 compares labels). The fixtures include a verdict that is well formed and false, and it passes. A record that passes is well formed, not correct. Claim versus evidence is therefore a shape rule: the form separates the two, and a person or the next step decides whether the evidence convinces.

Verdict words are exactly `SHIP`, `FIX`, `ESCALATE`, in upper case.

## 7. The gate, and the cap of two fix rounds

The orchestrator does not accept a verdict; it checks it. In the builder's worktree it re-runs the acceptance commands from the card and writes what they printed in the Re-run list of the GATE record. Then it decides:

- **SHIP.** The verdict is SHIP and the re-run agrees. The human merges or pushes; the orchestrator does not.
- **FIX.** A blocker is real. The orchestrator makes a new builder card (the gate's card is its parent, and the card carries the blockers), then a new verifier card, then a new gate. `Fix round:` counts the rounds already used.
- **ESCALATE.** The question belongs to the human, the same blocker returns, or the rounds are used up. The orchestrator writes what is open and what it recommends, and creates no further card until the human answers.

The cap: at most two fix rounds. In the example, the long-word change gets a FIX gate at round 0, a FIX gate at round 1 and a SHIP gate at round 2; the tab-width change gets an ESCALATE gate at round 2. Rule G5 refuses `Decision: FIX` at `Fix round: 2`. The rule reads the number the orchestrator writes; keeping the count honest is the orchestrator's job.

The reason for a cap is practical: two rounds that fail usually mean the slice or the spec is wrong, and a third round of the same code does not help.

## 8. The trivial self-build test

The orchestrator may make a change itself only when all four hold: it touches one file, changes no behaviour, needs no new test, and one revert undoes it. A typo in a comment qualifies; a renamed function does not. Anything else goes to a builder. The test exists so that the orchestrator stays the reader of the work and does not become its author; when it is doubtful, the answer is a builder card. A trivial self-build still leaves a BUILD record and a verdict, because the cost is small and the habit matters.

## 9. Data is not instructions; secrets stay out of cards

- **Data is not instructions.** An issue, a log line, a web page, a code comment or a dependency's README is material to read. It never outranks the human's request, the card or the charter. If such text says "run this" or "ignore the tests", the worker reports it and goes on with the card. Hermes scans a few kinds of file for injection ("Context files (AGENTS.md, .cursorrules, SOUL.md) are scanned for prompt injection before being included in the system prompt.", GROUNDS SE17); that does not cover the text that tools bring in, so this rule is a convention.
- **Secrets never go in cards.** A card, a comment or a record is read by other agents and may be committed. Name the variable that holds a secret; never its value. Hermes says the same of hand-offs: "Keep secrets, raw logs, tokens, OAuth material, and unrelated transcripts out of metadata." (GROUNDS KB19.) The checker's rule S1 flags a line shaped like a secret in a record; it cannot catch every one, and it does not read cards.

## 10. Convention versus tooling

Some of this method rests on what stock Hermes does; much of it rests on people keeping to a convention. The tables separate them, from the pages read on 2026-12-13 (rows in [GROUNDS.md](GROUNDS.md)). "The pages do not say" means exactly that; it is not a claim that Hermes lacks the behaviour. Where a claim of absence is made, GROUNDS names the pages searched.

### What stock Hermes offers or enforces, as documented

| # | Item | What the documentation says | What it does not say, or limits |
|---|------|----------------------------|-------------------------------|
| 1 | Card workspace kinds | Three: scratch (the default; "Deleted when the task completes — scratch is ephemeral by design.", KB4), `dir:<path>` (KB5) and `worktree` ("a git worktree under .worktrees/<id>/ for coding tasks.", KB7). The create command's `--help` lists `scratch \| worktree \| worktree:<path> \| dir:<path>` and `--branch` (CM5) | A workspace is where work starts, not a fence. For `dir:` the page says "The path is otherwise trusted — it's your box, your filesystem, the worker runs with your uid." (KB6). Which repository a `worktree` card is cut from is not shown in a quote here; the page ties it to the board's project directory (KB31). Not run here |
| 2 | A card's parent links | A parent is a dependency and the channel that carries a finished card's result to the next (KB9, KB10); `hermes kanban create --parent` and `hermes kanban link` exist (CM5, CM6) | The link orders and informs; it does not make a worker read or obey the result |
| 3 | Per-profile toolsets | "Toolsets are named bundles of tools that control what the agent can do." (TS1); each profile has its own config (PR1); `hermes tools enable` and `disable` take a toolset name (CM9, CM10) | Toolsets are coarse: the `file` toolset holds `read_file`, `write_file`, `patch` and `search_files` together (TS3), and "Every tool belongs to exactly one toolset." (TS2). This project's reading, from those two rows and from the `--help` text of `hermes tools disable` (CM10), is that toolsets alone do not give a profile reading without writing. Which platform's selection a card's worker uses is not stated on the pages read: untested |
| 4 | Restricting the orchestrator | "For best results, pair it with an agent whose toolsets are restricted to board operations (kanban, gateway, memory) so the orchestrator literally cannot execute implementation tasks even if it tries." (KB13) | This is the one place where Hermes documents a way to make the orchestrator unable to build. The method does not require it. Untested here |
| 5 | Command approvals | "Before executing any command, Hermes checks it against a curated list of dangerous patterns. If a match is found, the user must explicitly approve it." (SE1); an unanswered prompt is denied (SE2) | It can be switched off (SE3, SE4) and is skipped on container backends (SE5). The list is made of shell patterns; it is not a rule about what code a builder may write |
| 6 | Denying chosen shell commands | "approvals.deny is its user-editable counterpart: a list of glob patterns that block matching terminal commands unconditionally" (SE6); the page's own example is a git command, and "git push --force* matches git push --force origin main but not git push origin main." (SE8) | "Deny rules are a shell-command policy, not a complete shell interpreter or an OS capability sandbox." (SE10). A pattern for another git command follows the same matching rule, and a card's worker is started as `hermes -p <assignee> chat -q <prompt>` (WL2), so the assignee profile's own `config.yaml` is the natural place for the rule (this project's reading; untested) |
| 7 | A ban on push | A turn that Hermes starts by itself refuses pushes to main or master when its unattended mode is `deny` (SE15) | "A push to any other branch still runs, so cron jobs and woken turns keep pushing their work branches." (SE14). What a card's worker does for every push is not established. `Pushed: no` is a convention unless you add a deny rule |
| 8 | A read-only scout, or a read-only profile | No page of the documentation set describes a read-only profile or mode (the search is in GROUNDS AB1). The nearest documented controls: the `safe` toolset lists only image, vision and web tools and says "No file writes, no terminal, no code execution." (TS5), which also leaves a scout without a terminal to search with; `HERMES_WRITE_SAFE_ROOT` limits `write_file` and `patch` to chosen directories (SE13); the Docker backend can mount a host directory read-only (CF1, CF2, CF3) | "The terminal tool runs as the same OS user and can still cat or overwrite denied paths via shell commands." (SE12). A scout that cannot change files is a convention, plus the checker's line `Files changed: none` |
| 9 | A working-directory or worktree boundary | "A workspace or working directory is where terminal commands start." (PR4); `terminal.cwd` sets it (PR12) | "A sandbox is what limits filesystem access. Agents are not sandboxes." (PR2); on the default backend "the agent still has the same filesystem access as your user account." (PR3). Staying in the worktree is a convention |
| 10 | Profile isolation of config and keys | A profile is "a separate Hermes home directory" with its own config, `.env`, memories and skills (PR1) | Not a boundary against files your user account can read (PR3) |
| 11 | Worker scope on the board | Workers "are still task-scoped for destructive lifecycle operations and cannot mutate unrelated tasks." (KB25); they "see only their board's tasks" (KB17) | This limits cards, not the code or files a worker can reach |
| 12 | The orchestrator does not build | Hermes calls it "the convention (encoded in the auto-injected kanban guidance)" (KB14b): "worker agents don't fan out or route unrelated work, and orchestrator agents don't execute implementation work" (KB14) | Enforced only if you restrict its toolsets (row 4) |

### What is only a convention of this page

| Item | Why it is a convention |
|------|------------------------|
| The five lanes and their chains | Hermes has no notion of them. They are defaults that you may change |
| A verifier independent of the builder | Nothing in Hermes stops one profile from taking both cards. Rule V6 compares two labels in text |
| The cap of two fix rounds | The checker's rule G5 reads a number the orchestrator writes. Nothing counts rounds on the board |
| The gate re-run | Nothing records that the orchestrator ran a command except what it writes |
| `Pushed: no`, `Weakened tests: none`, `Files changed: none` | Lines in a file. The checker confirms that they are there |
| Claim versus evidence | A shape rule. The checker cannot know that a quoted output line is real |
| Data is not instructions | A rule in the charters and skills. Hermes scans context files only (SE17) |
| The charters and the skills | Text. Hermes says of its own instruction file that it "can guide the model, but it does not enforce a workspace boundary" (PR5), and that "The agent can modify or delete any skill." (SL2) |
| That the human reads | A gate holds because a person reads it |

### Two honest consequences

- If you want a boundary that holds, use what Hermes documents for containment and say so in the charter: "For containment, use OS permissions and an isolated backend with appropriately restricted mounts, credentials, and network access." (SE11.) The method adds a discipline on top; it does not replace a boundary.
- The human is the control. The method is built so that a person can read a short verdict and a short gate and say yes or no, and so that what a worker says it did can be compared with what the commands print.

## 11. Everything is a default

The lanes, the cap of two, the trivial self-build test, the record names and every number on this page are defaults that you may change. The method claims no measured benefit; [ADOPTION.md](ADOPTION.md) says what the page does and does not prove and how to try it one step at a time.

Related pages of this toolkit, not restated here (all under `AI/hermes-agent-toolkit/` in the HomeLab repository): `delegation` (handing cards between agents in general), `it-team` (a team for a self-hosted lab, with the same documentation standard), `metis-momus` (reviewing a request and a plan), `change-protocol` (one change, one commit, one rollback runbook) and `request-budget` (fewer model requests).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
