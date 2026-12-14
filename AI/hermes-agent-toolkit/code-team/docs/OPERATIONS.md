# Operations

**Abstract.** This page shows how to set the team up on stock Hermes (one board, four profiles, the human subscribed to the cards, a card for each step), how to run the checker on the records, how to read a failure, and how a fast lane and a bug lane run from the first card to the gate, with the record each step leaves behind. Every Hermes command here has its `--help` line in [GROUNDS.md](GROUNDS.md), section "Commands", and **none of the commands that create, change or delete was run while writing this page**; their flags come from `--help` only. The checker's output below is real.

As of 2026-12-13 (Hermes v0.22.6 read from its help text).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Decide first whether you want this at all: [ADOPTION.md](ADOPTION.md). What each step means: [METHOD.md](METHOD.md).

## 1. What you need

- A repository under git, with a command that runs its tests.
- Python 3.10 or newer (the checker, the installer and the check script use the standard library only).
- For the roles: stock Hermes with profiles, the kanban board and a gateway that starts cards (GROUNDS KB23). To read the documents and run the checker, nothing else.
- A person who reads the GATE records and who is reachable when a card escalates.
- Kanban is single-host: "Kanban is deliberately single-host." (GROUNDS KB21.) The board and its workers run on one machine.

## 2. Where the records live

Records are plain files in a folder of your choice that is kept under git, for example `team-records/` in the repository, or a separate repository. Name each `YYYY-MM-DD-<slug>-<KIND>.md` (a fix round adds `-fix1` or `-fix2` before the kind). Do not rely on the card's scratch workspace to keep them: Hermes says of it "Deleted when the task completes — scratch is ephemeral by design." (GROUNDS KB4.) A card tells the worker the records folder, either by a workspace of kind `dir:<absolute path>` or by writing the path in the card.

## 3. Provisioning the roles on stock Hermes

Each command has its `--help` line in GROUNDS. Try them on a scratch board and throwaway profiles first. `<...>` marks a value you choose.

### 3a. A dedicated board

A board keeps this work in its own queue: Hermes describes boards as a way to "separate unrelated streams of work — one per project, repo, or domain" (GROUNDS KB16), and its workers "see only their board's tasks" (GROUNDS KB17).

```bash
hermes kanban boards create code-team --name "Code team"
```

`code-team` is a slug of your choosing. `--switch` makes it the active board for later commands (GROUNDS CM7); without it, name the board with the `--board <slug>` option that `hermes kanban --help` shows (GROUNDS CM8). The command also takes `--default-workdir` for the board's default workspace path (GROUNDS CM7); the settings text ties a board's project directory to the workspace each new card inherits ("git repo → preserved worktree, plain dir → preserved directory", GROUNDS KB31). Which you want is yours to test.

### 3b. One profile per role

Create a profile for the orchestrator, one for the scout, one for the builder and one for the verifier. Give each a description: Hermes says to pass `--description` "so the orchestrator knows what it's good at" (GROUNDS PR11).

```bash
hermes profile create <orchestrator-profile> --description "Turns requests into specs and cards, runs the gate. Writes no product code."
hermes profile create <scout-profile> --description "Answers one question about a repository with sources. Changes no file."
hermes profile create <builder-profile> --description "Builds one slice, test first, in its own worktree. Never pushes."
hermes profile create <verifier-profile> --description "Re-runs commands and judges a build independently. Fixes nothing."
```

Create profiles blank. Do not use `--clone` from a profile that holds other credentials: `--clone` "Copies your current agent's config.yaml, .env, SOUL.md, skills, and the curated memory files" (GROUNDS PR8, CM4), and even a blank profile "gets the current agent's API keys (bot tokens and allowlists left out) and model" (GROUNDS PR7). That is the model key, not a project credential.

Put each role's charter (from `tools/code-team/templates/roles/`, filled in) in that profile's own instructions. Hermes says of its instruction file that it "can guide the model, but it does not enforce a workspace boundary" (GROUNDS PR5): a charter is advice. Use two different profiles for builder and verifier: rule V6 compares their labels, and the labels should name two real, different profiles.

### 3c. The orchestrator needs the board tools

Dispatcher-spawned workers get task-scoped board tools. An orchestrator that creates and links cards needs the board toolset. Hermes shows the command: `hermes -p planner tools enable kanban` (GROUNDS KB22; `--help` in CM9). `-p <profile>` runs a command against a named profile's home (GROUNDS PR9, CM2).

```bash
hermes -p <orchestrator-profile> tools enable kanban
```

This changes the orchestrator profile's own configuration. The workers do not need it.

*Optional, and a trade.* Hermes documents pairing an orchestrator with "an agent whose toolsets are restricted to board operations (kanban, gateway, memory) so the orchestrator literally cannot execute implementation tasks even if it tries." (GROUNDS KB13.) `hermes tools disable <toolset>` exists (GROUNDS CM10). It was not run here, and the method as written asks the orchestrator to run `codecheck.py` and to re-run the acceptance commands at the gate, which need a terminal. A restricted orchestrator therefore cannot do the gate's re-run itself; adopt the restriction only if someone else runs those commands. Most adopters should leave it as a convention (METHOD section 10, row 4).

### 3d. Start the gateway

The dispatcher runs inside the gateway: "if the gateway is up, ready tasks get picked up on the next tick (60s by default)." (GROUNDS KB23.) Hermes's quick start starts it with `hermes gateway start` (GROUNDS KB24), and `hermes gateway status` shows whether it runs (GROUNDS CM13). If you already run a gateway for other work, check how it serves the profiles you created before starting another one: the `--help` text warns that `--force` starts "a separate gateway for this profile even when the default multiplexer already serves it (not recommended: two pollers on one bot token, port conflicts)".

### 3e. Subscribe the human to the cards

The human should see blocks and completions. For a task created from a chat, Hermes says the creator "is subscribed to its completion and block events by default" (GROUNDS KB18), while "a classic CLI, cron or scripted create is not" (GROUNDS KB18b). A card created from a script or a classic terminal needs an explicit subscription, one per card:

```bash
hermes kanban notify-subscribe <card-id> --platform <platform> --chat-id <chat-id>
```

The flags are from `--help` (GROUNDS CM12). A subscription "removes itself automatically once the task reaches done or archived" (GROUNDS KB30). Use your own platform and chat id; neither is published here.

### 3f. Credentials

Each profile has its own environment file: "Each agent has its own .env file." (GROUNDS PR6.) Put there only what that role needs, as variable names the cards refer to. Restrict the file with the operating system's permissions (GROUNDS SE21). A profile is not a sandbox: on the default backend "the agent still has the same filesystem access as your user account" (GROUNDS PR3). Never put a secret in a card; name the variable. Hermes strips sensitive variables from child processes (GROUNDS SE20); whether a variable from a profile's file reaches the commands a builder runs was not tested.

### 3g. Install the skills

```bash
python3 -I -B install.py --target hermes --prefix <scratch-folder> --dry-run
python3 -I -B install.py --target hermes --prefix <scratch-folder>
```

Try a scratch folder first; [INSTALL.md](INSTALL.md) shows a real trial. Without `--prefix` the skills go to the default skills folder ("All skills live in ~/.hermes/skills/", GROUNDS SL1), which belongs to your default profile. To give them to named profiles only, copy the skill folders into each profile's own skills folder by hand; that was not tested. `hermes kanban create --skill <name>` can force-load a skill into a card's worker (GROUNDS CM5).

### 3h. Create a card

The orchestrator creates cards with its board tools ("Agents drive the board through a dedicated kanban_* toolset", GROUNDS KB32). A person creates the same card like this:

```bash
hermes kanban create "Fix long words in wrap()" --assignee <builder-profile> --body-file card.md --parent <parent-card-id> --workspace dir:<absolute path of the worktree>
```

`card.md` is a filled `tools/code-team/templates/card-body.md`. `--body-file` reads the opening post from a file, which keeps newlines intact; `--parent` is repeatable; `--workspace` takes `scratch | worktree | worktree:<path> | dir:<path>`; `--branch` names the branch of a worktree card (GROUNDS CM5). Two ways to give a builder its worktree:

1. **A worktree you make with git, named on the card** (documented parts only): from the repository, `git worktree add -b <branch> <path>` (GROUNDS CM15), then `--workspace dir:<absolute path>`. Hermes says of a `dir:` workspace: "Must be an absolute path." (GROUNDS KB5.)
2. **Hermes's own `worktree` kind**: `--workspace worktree --branch <branch>`. Hermes says: "Worker-side git worktree add creates it, using --branch when provided." (GROUNDS KB8.) Which repository it is cut from was not tested.

**One observation, not documented behaviour.** `hermes kanban create --help` describes `--skill` as "Skill to force-load into the worker" (GROUNDS CM5). In the author's setup, a card created with `--skill <name>` whose assignee profile did not have a skill of that name made the worker exit within seconds, twice, and the card blocked (the board showed "Kanban owner refused: Kanban execution unknown"). The same card without `--skill` ran. It was seen once, on one version, and the cause was not examined. Check that the profile has the skill before you force it, or do not force skills. `hermes kanban edit` does not change a card's skills (its `--help` lists no such option, GROUNDS CM19), so a wrong card is archived and filed again with a new idempotency key.

Add a dependency later with `hermes kanban link <parent_id> <child_id>` (GROUNDS CM6). Read a card with `hermes kanban show <card-id>`; answer a blocked card with `hermes kanban comment <card-id> "<answer>"`, then `hermes kanban unblock <card-id> --reason "<why it may go on>"` (GROUNDS CM14).

### 3i. When a worker stops

A worker that cannot meet its card blocks it with a reason. Hermes routes by kind: "needs_input/capability/transient (surface to a human)" (GROUNDS KB29). The unblock tool belongs to the orchestrator tools: "(Orchestrators) restore a blocked task to its source phase (review or ready), or todo while a parent remains open." (GROUNDS KB26.) The pages do not say that only a person may unblock, so keeping the human as the one who answers an escalation is a convention you keep by reading the board.

## 4. Running the checker

```bash
python3 -I -B tools/code-team/codecheck.py [--as recon|build|verdict|gate] [--dir DIR] FILE...
```

The kind of a file comes from its name: `-RECON.md`, `-BUILD.md`, `-VERDICT.md` or `-GATE.md`. `--as` forces the kind (needed for the unfilled templates, named `recon.md`, `build.md`, `verdict.md` and `gate.md`). `--dir` adds every record below a folder and cross-checks the chain. It reads only, writes nothing and prints a file's content only as the line number of a failure.

| Exit code | Meaning |
|-----------|---------|
| 0 | every file valid |
| 1 | at least one file invalid |
| 2 | usage error, a file with no suffix and no `--as`, or an unreadable file |

The invented example, real output (the lines are the files in the example folder):

```text
$ python3 -I -B tools/code-team/codecheck.py tools/code-team/example/*-RECON.md tools/code-team/example/*-BUILD.md tools/code-team/example/*-VERDICT.md tools/code-team/example/*-GATE.md
OK tools/code-team/example/2026-03-09-long-word-RECON.md
OK tools/code-team/example/2026-03-02-width-check-BUILD.md
... (one OK line for each of the other fourteen records)
RESULT: VALID
rc=0
```

An unfilled template is refused, on purpose:

```text
$ python3 -I -B tools/code-team/codecheck.py --as verdict tools/code-team/templates/verdict.md
FAIL tools/code-team/templates/verdict.md: V2: needs a line 'Verdict:' that is exactly SHIP, FIX or ESCALATE (upper case)
FAIL tools/code-team/templates/verdict.md: V3: needs a line 'Build:' naming a file that ends -BUILD.md
FAIL tools/code-team/templates/verdict.md: V3: needs a line 'Verifier:' with a value
FAIL tools/code-team/templates/verdict.md: V4: line 9: a criterion has the form '- C<n>: <criterion> | claim: <text> | evidence: <command> -> "<output line>"' (or evidence: none)
RESULT: INVALID
rc=1

$ python3 -I -B tools/code-team/codecheck.py tools/code-team/templates/verdict.md
codecheck: tools/code-team/templates/verdict.md: not named -RECON.md, -BUILD.md, -VERDICT.md or -GATE.md; use --as recon|build|verdict|gate
rc=2

$ python3 -I -B tools/code-team/codecheck.py /nonexistent-VERDICT.md
codecheck: /nonexistent-VERDICT.md: cannot read (No such file or directory)
rc=2
```

To check a whole folder together, with the chain, use `--dir`. A VERDICT's `Build:` must name a BUILD file in the set, and a GATE's `Verdict:` a VERDICT file in the set:

```bash
python3 -I -B tools/code-team/codecheck.py --dir tools/code-team/example
```

It ends `RESULT: VALID` for the example. A pass means the shape is right. It does not mean any claim is true.

## 5. Reading a failure

Each failure line is `FAIL <path>: <rule id>: <message>`. The rule ids are listed in [METHOD.md](METHOD.md) section 6. Real examples from the fixtures, one rule each:

```text
FAIL bad/R5-source-RECON.md: R5: line 8: a finding must end with a source in [square brackets] (a path:line, a command followed by ->, or a URL)
FAIL bad/B4-red-BUILD.md: B4: under Tests the line 'Red:' needs a command, '->' and a quoted result
FAIL bad/G6-rerun-GATE.md: G6: needs a Re-run heading with an item '<command> -> "<output line>"'
FAIL bad/G5-fix-at-2-GATE.md: G5: Decision FIX at Fix round 2: after two fix rounds the decision is SHIP or ESCALATE
FAIL bad-pairs/V6-same-person/2026-12-01-pair-VERDICT.md: V6: the Verifier is the same as the Builder in 2026-12-01-pair-BUILD.md; the verifier must be independent
FAIL bad-pairs/G7-ship-over-fix/2026-12-01-pair-GATE.md: G7: Decision SHIP but 2026-12-01-pair-VERDICT.md is not a SHIP verdict
FAIL bad/S1-secret-BUILD.md: S1: line 24 has the shape of a secret; secrets never go in a record (use a $VARIABLE name)
```

| Failure | Usual cause | What to do |
|---------|-------------|------------|
| R5 / B4 / G6 | A finding without a source, or a test or re-run line without the command, `->` and a quoted line | Add the source or the real output line. Do not invent one to pass |
| V4 | A criterion not in the fixed form | Rewrite the line in the form `- C1: ... \| claim: ... \| evidence: ... -> "..."` |
| V5 | SHIP with a blocker or an unsupported criterion; FIX with no blocker | Change the verdict word or the findings so that they agree |
| V6 | The verifier's label equals the builder's | A different profile must judge; fix the card, not the label |
| G5 | FIX at round 2 | Decide SHIP or ESCALATE |
| G7 | SHIP over a verdict that is not SHIP | Re-run, then FIX or ESCALATE |
| S1 | A line shaped like a secret | Remove it, name the variable, and rotate the secret if it was real |
| exit 2 | A missing file, no suffix, or a bad `--dir` | Name the file as `...-KIND.md` or pass `--as` |

A verdict that is well formed and false passes: [METHOD.md](METHOD.md) section 6 says why, and the fixture `tools/code-team/tests/fixtures/good/F1-false-claim-VERDICT.md` is there to show it.

## 6. A worked flow, with the records it produces

Both flows use the invented example in `tools/code-team/example/` (a small function `wrap(text, width)`; every name, path and output in it is made up; nothing was run). Each step is a card whose parent is the card before it.

### 6a. A fast lane: one guard clause

| Step | Card | Who | Record | Checker |
|------|------|-----|--------|---------|
| 1 | Build the guard (`width` below 1 raises `ValueError`) | Builder | `2026-03-02-width-check-BUILD.md` | `codecheck.py` on the file |
| 2 | Judge it (parent: step 1) | Verifier | `2026-03-02-width-check-VERDICT.md`, `Verdict: SHIP` | `codecheck.py --dir` (pair with the BUILD) |
| 3 | Gate (parent: step 2) | Orchestrator | `2026-03-02-width-check-GATE.md`, `Decision: SHIP`, `Fix round: 0` | `codecheck.py --dir` (pair with the VERDICT) |

At step 3 the orchestrator re-runs the suite in the worktree and records what it printed under Re-run. Then it tells the human, who merges and pushes.

### 6b. A bug lane: a long word, two fix rounds

| Step | Card | Who | Record |
|------|------|-----|--------|
| 1 | Where does `wrap()` split a word longer than the width? | Scout | `2026-03-09-long-word-RECON.md` (findings with `path:line` sources, unknowns) |
| 2 | Build: split long words (the first test reproduces the bug) | Builder | `2026-03-09-long-word-BUILD.md` |
| 3 | Judge | Verifier | `...-long-word-VERDICT.md`: FIX, one `[blocker]` (two words of exactly the width give an empty line) |
| 4 | Gate | Orchestrator | `...-long-word-GATE.md`: FIX, `Fix round: 0`; its re-run shows the blocker |
| 5 | Fix 1 build, then verdict, then gate | Builder, verifier, orchestrator | `...-long-word-fix1-BUILD.md`, `-fix1-VERDICT.md` (FIX: runs of spaces), `-fix1-GATE.md` (FIX, `Fix round: 1`) |
| 6 | Fix 2 build, then verdict, then gate | Builder, verifier, orchestrator | `...-long-word-fix2-BUILD.md`, `-fix2-VERDICT.md` (SHIP), `-fix2-GATE.md` (SHIP, `Fix round: 2`) |

A third track, `2026-03-16-tab-width-fix2-...`, shows the other end of the cap: after the second fix round the verdict is ESCALATE (a question only the human can answer), and the gate is `Decision: ESCALATE`, `Fix round: 2`. No further card is made.

### 6c. What each flow leaves behind

- A folder of records that a person can read in order, and that `codecheck.py --dir` checks as a chain.
- Commits in the builders' branches; nothing pushed.
- Cards on the board, with their results.

## 7. Day to day

- Run `codecheck.py --dir <records folder>` before every gate and before a human reads one.
- Keep `lanes.md` current; when you change a lane, change the card template that it uses.
- When a verdict and a re-run disagree, trust the re-run and read why.
- Prune what you do not use: an unused role is a cost without a control.

## 8. Undoing it

| What | How | `--help` line |
|------|-----|---------------|
| The skills | `python3 -I -B install.py --target hermes --uninstall` | [INSTALL.md](INSTALL.md) |
| The board | `hermes kanban boards rm code-team` archives it; `--delete` removes it for good | GROUNDS CM16 |
| A profile | `hermes profile delete <name>` | GROUNDS CM3 |
| The records | They are files in your repository; delete or keep them | |
| Worktrees | `git worktree remove <path>` | GROUNDS CM15 |

Hermes says of deleting a profile: "This stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data." (GROUNDS PR13.) Export anything you want to keep first.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
