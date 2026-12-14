# Operations

**Abstract.** This page shows how to set the method up on stock Hermes and how to work with it day to day: the runbooks repository, the profiles and board, the two credentials per operator, running the checker, reading a failure, and a worked flow of a T1 and a T2 change with the files each produces. Every Hermes command here is one whose `--help` text or documentation quote is in [GROUNDS.md](GROUNDS.md); none of the commands that create or change something was run while writing this page, and each says so.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Decide first whether any of this suits you ([ADOPTION.md](ADOPTION.md)). The reasons behind the steps are in [METHOD.md](METHOD.md). Angle brackets such as `<name>` are for you to fill in.

## 1. What you need

- Hermes with profiles and the kanban board, and a gateway that can start cards. Hermes says its dispatcher runs inside the gateway: "if the gateway is up, ready tasks get picked up on the next tick (60s by default)." (GROUNDS H17.)
- Python 3.10 or newer and `git`.
- The it-team folder, kept at a path that every operator profile can read, because the checker runs from it.
- A human who will read plans.

## 2. The runbooks repository

The repository is your own and holds the paper trail. Keep it separate from the it-team folder.

```
runbooks/<domain>/YYYY-MM-DD-<slug>-PLAN.md      what will be done, written before
runbooks/<domain>/YYYY-MM-DD-<slug>-APPLY.md     what was done, written while applying
lab/inventory.md  lab/network-map.md  lab/credentials-map.md  lab/restore/
shared/tier-table.md
```

Create it:

```bash
mkdir my-lab-runbooks && cd my-lab-runbooks
git init
mkdir -p runbooks/network runbooks/storage runbooks/platform runbooks/access runbooks/home lab/restore shared
cp <it-team folder>/tools/it-team/templates/runbooks-readme.md README.md
cp <it-team folder>/tools/it-team/templates/tier-table.md shared/tier-table.md
```

Then edit `README.md` and `shared/tier-table.md`: the human names the management-path pair, the console access of each system and, once, the quiet hours. `lab/credentials-map.md` lists variable **names only**, never values; the README template shows its columns. Secrets never enter this repository, and a secret committed once stays in its history.

Commit a plan before the change it describes and an apply record after:

```bash
git add runbooks/network/2026-11-03-dns-rewrite-PLAN.md
git commit -m "plan: dns rewrite for the wiki name"
```

The folder names under `runbooks/` are yours. The checker finds plan and apply files by their names, which end `-PLAN.md` and `-APPLY.md`. Git does not track an empty folder, so the folders appear in the repository when the first file in each is committed. The commands above were tried in a scratch folder on 2026-12-13: `plancheck.py --dir runbooks` printed `RESULT: VALID` for a copy of the example DNS plan and apply record.

## 3. Provisioning the roles on stock Hermes

Each command below has its `--help` line in [GROUNDS.md](GROUNDS.md), section "Commands". **None of the commands in this section was run while writing this page**, because each creates or changes something; their flags come from `--help` only. Try them on a scratch board and a throwaway profile first.

### 3a. A dedicated board

Hermes says: "Boards let you separate unrelated streams of work — one per project, repo, or domain — into isolated queues." (GROUNDS H15.) Workers "see only their board's tasks" (GROUNDS H16), so a dedicated board keeps this work apart from the rest of your setup.

```bash
hermes kanban boards create it-ops --name "IT operations"
```

`it-ops` is a slug of your choosing. Add `--switch` to make it the active board for later commands (GROUNDS C7); without it, name the board for each command with the `--board <slug>` option that `hermes kanban --help` shows (GROUNDS C5).

### 3b. One profile per role

Create a profile for the lead, one for each operator and one for the reviewer. Give each a description: Hermes says to pass `--description` at create time "so the orchestrator knows what it's good at" (GROUNDS P7).

```bash
hermes profile create <lead-profile> --description "Turns requests into cards, checks plans, dispatches operators. Changes nothing on lab systems."
hermes profile create <network-operator-profile> --description "Reads and changes the firewall and name resolution when a card says so."
```

Create profiles blank. Do not use `--clone` from a profile that holds other credentials: `--clone` "Copies your current agent's config.yaml, .env, SOUL.md, skills, and the curated memory files" (GROUNDS P9, C3), and even a blank profile "gets the current agent's API keys (bot tokens and allowlists left out) and model" (GROUNDS P8). That is the model key, not a product credential.

Put each role's charter (from `tools/it-team/templates/roles/`, filled in for your lab) in that profile's own instructions. Hermes says of its own instruction file, SOUL.md, that it "can guide the model, but it does not enforce a workspace boundary" (GROUNDS P10): a charter is advice too.

### 3c. The lead needs the board tools

Dispatcher-spawned workers get task-scoped board tools on their own. A lead that creates and links cards needs the board toolset. Hermes documents: "Enable the kanban toolset for the agent and platform that should orchestrate work" with `hermes -p <profile> tools enable kanban` (GROUNDS H14, H24, C18). The `-p <profile>` option runs a command against a named profile's home (GROUNDS P12, C21).

```bash
hermes -p <lead-profile> tools enable kanban
```

This changes the lead profile's own configuration. Operators do not need it.

### 3d. Start the gateway

The dispatcher runs inside the gateway (GROUNDS H17). Hermes's quick start starts it with `hermes gateway start` (GROUNDS H26), and `hermes gateway status` shows whether it is running (GROUNDS C17). If you already run a gateway for other work, check how it serves the profiles you created before starting another one: the `--help` text warns that `--force` starts "a separate gateway for this profile even when the default multiplexer already serves it (not recommended: two pollers on one bot token, port conflicts)".

### 3e. Subscribe the human to the cards

The human should see blocks and completions: the gateway's notifier delivers one message per terminal event, including those two (GROUNDS H12). Hermes says: "A gateway, TUI or Desktop chat that creates a task is subscribed to its completion and block events by default; a classic CLI, cron or scripted create is not" (GROUNDS H11). A card created by a script or from a classic terminal needs an explicit subscription, one per card:

```bash
hermes kanban notify-subscribe <card-id> --platform <platform> --chat-id <chat-id>
```

The flags are from `--help` (GROUNDS C15). Subscriptions remove themselves when the card is done or archived (GROUNDS H25). Use your own platform and chat id; neither is published here.

### 3f. Per-profile credentials

Each profile has its own environment file: "Each agent has its own .env file." (GROUNDS P2.) In the default layout it is `~/.hermes/profiles/<profile>/.env`, as the Hermes profiles page shows for a profile named `coder`. Put there the variable names the card templates refer to, for example `FIREWALL_READ_TOKEN` and `FIREWALL_WRITE_TOKEN` (invented names). Then:

- Restrict the file with the operating system's permissions. Hermes recommends: "Store secrets securely — keep API keys in ~/.hermes/.env with proper file permissions" (GROUNDS S15).
- Record the **names** (not values) in `lab/credentials-map.md`.
- Check effective permissions before any write work (METHOD.md section 6).
- Know the limit: both tokens sit in a file a terminal-using agent running as your user may be able to read ("the agent still has the same filesystem access as your user account", GROUNDS P4; the terminal "can still cat or overwrite denied paths", GROUNDS S9). Two tokens are a discipline, not a boundary.

Whether a variable from a profile's environment file reaches the commands an operator runs depends on Hermes's own filters. Hermes says it strips sensitive variables from child processes ("Both execute_code and terminal strip sensitive environment variables from child processes to prevent credential exfiltration by LLM-generated code", GROUNDS S13) and documents `terminal.env_passthrough` for names that must pass ("For env vars not declared by any skill, add them to terminal.env_passthrough in config.yaml:", GROUNDS S14). **This was not tested here.** Test with a harmless variable and the check `[ -n "${NAME:-}" ] && echo set || echo unset`, which prints nothing secret.

### 3g. Install the skills

```bash
python3 -I -B install.py --target hermes --prefix <scratch-folder> --dry-run
python3 -I -B install.py --target hermes --prefix <scratch-folder>
```

Try it on a scratch folder first; [INSTALL.md](INSTALL.md) shows the real output of a trial. Without `--prefix` the skills go to the default skills folder, which belongs to your default profile ("All skills live in ~/.hermes/skills/", GROUNDS K1). To give them to a named profile only, copy the skill folders you want into that profile's own skills folder by hand. That was not tested.

### 3h. Create a card

A person creates a card like this; the lead's own tool call does the same job (GROUNDS H3).

```bash
hermes kanban create "Read the DNS filter settings" --assignee <network-operator-profile> --body-file card.md
```

`card.md` is a filled `templates/card-body.md`. The flags `--assignee`, `--body-file` and `--parent` are from `--help` (GROUNDS C10). `--body-file` reads the opening post from a file, which keeps newlines intact. A card runs in a scratch workspace by default, and Hermes says of it: "Deleted when the task completes — scratch is ephemeral by design." (GROUNDS H22.) Write plans and apply records into the runbooks repository, not only into the scratch workspace; the `--workspace` option takes `dir:<path>` for a folder you name (GROUNDS C10).

### 3i. When an operator stops

An operator that finds something different from the plan stops and blocks its card with a reason. Hermes routes the card by the kind of block: "needs_input/capability/transient (surface to a human)" (GROUNDS H7). The human can step in at any point: Hermes lists "Comment / unblock at any point" for a human in the loop (GROUNDS H9). The human reads the reason and answers with a comment, then returns the card to the work pool:

```bash
hermes kanban comment <card-id> "<the answer, in one or two sentences>"
hermes kanban unblock <card-id> --reason "<why it may go on>"
```

(Flags from `--help`, GROUNDS C14.) Remember what Hermes does not promise here: the unblock tool is one of the orchestrator tools (GROUNDS H8), so an agent with the board tools can also unblock. Keeping the human as the one who unblocks a T2 or T3 card is a convention that you keep by reading the board.

## 4. Running the checker

The checker reads files and checks their shape. It never runs a command, judges one, contacts a product or proves a backout works; it reads only and writes nothing.

```
python3 -I -B tools/it-team/plancheck.py [--as plan|apply] [--dir DIR] FILE...
```

The kind of a file comes from its name: `-PLAN.md` or `-APPLY.md`. `--as` forces the kind for every file (the unfilled templates are named `plan.md` and `apply.md`). `--dir` adds every matching file below a folder. When an apply record names a plan file that is in the same checked set, the checker also compares their tiers and the executor.

| Exit code | Meaning |
|-----------|---------|
| 0 | every file valid |
| 1 | at least one file invalid |
| 2 | usage error or an unreadable file |

Run on the invented example (output as it was on 2026-12-13, from this folder):

```text
$ python3 -I -B tools/it-team/plancheck.py tools/it-team/example/*-PLAN.md tools/it-team/example/*-APPLY.md; echo rc=$?
OK tools/it-team/example/2026-11-03-dns-rewrite-PLAN.md
OK tools/it-team/example/2026-11-10-firewall-rule-PLAN.md
OK tools/it-team/example/2026-11-17-hypervisor-upgrade-PLAN.md
OK tools/it-team/example/2026-11-03-dns-rewrite-APPLY.md
OK tools/it-team/example/2026-11-10-firewall-rule-APPLY.md
RESULT: VALID
rc=0
```

The unfilled templates are rejected on purpose:

```text
$ python3 -I -B tools/it-team/plancheck.py --as plan tools/it-team/templates/plan.md; echo rc=$?
FAIL tools/it-team/templates/plan.md: P2: needs a line 'Tier:' whose whole value is T1, T2 or T3
FAIL tools/it-team/templates/plan.md: P5: needs a line 'Management path:' with yes or no
FAIL tools/it-team/templates/plan.md: P6: needs a line 'Management-path pair:' with yes or no
RESULT: INVALID
rc=1

$ python3 -I -B tools/it-team/plancheck.py tools/it-team/templates/plan.md; echo rc=$?
plancheck: tools/it-team/templates/plan.md: not named -PLAN.md or -APPLY.md; use --as plan or --as apply
rc=2
```

To check your own repository, run it with `--dir`:

```bash
python3 -I -B <it-team folder>/tools/it-team/plancheck.py --dir runbooks
```

## 5. Reading a failure

A failing line has the form `FAIL <path>: <rule id>: <message>`. The message names a line number where it can and never prints file content. The rule ids:

| Rule | What it checks | Usual fix |
|------|----------------|-----------|
| P1 | First line is `# PLAN` and a title | Fix the first line |
| P2 | A line `Tier:` whose whole value is T1, T2 or T3 | Write exactly one tier |
| P3 | Headings containing Objective, Restore point, Blast radius, Backout, Verification, Steps | Add the missing heading |
| P4 | The Steps section holds at least one numbered item | Number the steps |
| P5 | `Management path: yes\|no`; if yes, the tier is T3 or a `Console access:` line has a value | Say how a person reaches the system |
| P6 | `Management-path pair: yes\|no`; if yes, the tier is T2 or T3 and a Reviews heading holds four numbered items | Add the four reviews, or fix the tier |
| P7 | T2 and T3 carry `Approval:` that is `pending` or `granted by <name> <YYYY-MM-DD>` | Write `pending` until the human grants it |
| P8 | A line `Executor:`; for T3 the value is `human` | Name the executor; T3 is `human` |
| P9 | A line `Window:` with a value | Write when the change may happen |
| A1 | First line is `# APPLY` | Fix the first line |
| A2 | A line `Plan:` naming a file that ends `-PLAN.md` | Name the plan |
| A3 | `Tier:` and `Executed by:`; tiers must match the plan; T3 needs `Executed by: human` | Match the plan; a T3 change is applied by the human |
| A4 | Headings Executed, Post-state, Live re-check, Deviations | Add the missing heading |
| A5 | Under Executed, a list item holding the word `result` or `->` | Write what came back |
| A6 | A line `Restore point:` with a value | Say what was saved |
| S1 | No line shaped like a secret | Replace the value with a `$VARIABLE` name, and rotate the secret if it was real |

Real failures from the test fixtures:

```text
$ python3 -I -B tools/it-team/plancheck.py tools/it-team/tests/fixtures/bad/P7-PLAN.md; echo rc=$?
FAIL tools/it-team/tests/fixtures/bad/P7-PLAN.md: P7: tier T2 needs a line 'Approval:' that is 'pending' or 'granted by <name> <YYYY-MM-DD>'
RESULT: INVALID
rc=1

$ python3 -I -B tools/it-team/plancheck.py --dir tools/it-team/tests/fixtures/bad-pairs/A3-t3-agent; echo rc=$?
FAIL tools/it-team/tests/fixtures/bad-pairs/A3-t3-agent/2026-12-01-pair-APPLY.md: A3: tier T3: 'Executed by:' must be 'human'
FAIL tools/it-team/tests/fixtures/bad-pairs/A3-t3-agent/2026-12-01-pair-APPLY.md: A3: 2026-12-01-pair-PLAN.md is tier T3: 'Executed by:' must be 'human'
OK tools/it-team/tests/fixtures/bad-pairs/A3-t3-agent/2026-12-01-pair-PLAN.md
RESULT: INVALID
rc=1
```

A pass means the file is well formed. It does not mean the plan is safe, the restore point exists or the backout works. Someone still has to read it.

## 6. A worked flow, with the files it produces

The invented lab in `tools/it-team/example/` has a hypervisor (`hv-alpha`), a router and firewall (`rtr-alpha`), a DNS filter (`dns-alpha`), a reverse proxy (`proxy-alpha`) and a storage box (`nas-alpha`). Its management-path pair is `rtr-alpha` and `hv-alpha`. Everything in it is invented.

### 6a. A T1 change: one DNS rewrite

1. **Request.** The human asks for the name `wiki.lab.example.com` to point at the proxy.
2. **Lead.** Classifies it T1: one reversible change on one system, an export is cheap. Writes a card for the DNS operator: tier T1, mode plan, systems: `dns-alpha` only, credential: the read-only variable, window: outside the quiet hours.
3. **Operator, plan mode.** Reads the rewrite list with the read-only credential. Writes `runbooks/network/2026-11-03-dns-rewrite-PLAN.md`: tier, executor, window, objective, a restore point (an export of the settings saved in the repository), blast radius (one name on one filter), a three-step backout, verification and steps. Runs `plancheck.py`, commits the plan.
4. **Lead.** Reads the plan against the checklist. No approval line is needed at T1 (rule P7 asks for it only at T2 and T3). Creates an apply card naming the plan file and the write credential.
5. **Operator, apply mode.** Takes the restore point, adds the rewrite, asks the filter for the new name and for one unrelated name. Writes `2026-11-03-dns-rewrite-APPLY.md` with each step as `what was done -> result: what came back`, the post-state, a live re-check fifteen minutes later and "Deviations: None." Runs the checker on plan and apply together and commits.
6. **Human.** Reads the apply record.

The files, in the example folder: `2026-11-03-dns-rewrite-PLAN.md` and `2026-11-03-dns-rewrite-APPLY.md`.

### 6b. A T2 change: one firewall rule (a management-path change)

1. **Request.** The proxy must reach the wiki backend on one port.
2. **Lead.** Classifies it T2: it touches `rtr-alpha`, half of the management-path pair, and "small never lowers a tier". Writes a plan card with `Management path: yes` and `Management-path pair: yes`.
3. **Operator, plan mode.** Writes `2026-11-10-firewall-rule-PLAN.md` with console access (the serial console of the host that runs the router), a restore point (a full configuration export and a virtual machine snapshot), a blast radius, a four-step backout whose last steps use the console, `Approval: pending`, and a Reviews section with four numbered items.
4. **Reviews, in order.** (1) The lead's checklist. (2) An independent plan review by a reviewer who did not write the plan. (3) A dry-run review of the exact rule and the one object it touches. (4) The human's approval: the human changes the line to `Approval: granted by <name> <date>` in a commit of their own.
5. **Lead.** Creates the apply card only after the approval line is there, and only when the human is reachable during the window.
6. **Operator, apply mode.** Takes the restore point, adds the rule, applies the change, runs the three verification probes and writes `2026-11-10-firewall-rule-APPLY.md` with the real results, including that the human confirmed the console page still answered.
7. **Lead and human.** Read the apply record and the live re-check taken twenty minutes later.

A changed plan restarts at review 1.

### 6c. A T3 change: prepared by an agent, run by the human

`2026-11-17-hypervisor-upgrade-PLAN.md` shows a plan whose executor is `human`. An agent writes the runbook, the restore points (backups of every virtual machine, each restored once to a scratch name) and the order to stop and start the systems. The approval stays `pending` until the human has read it. No apply record exists until the human has run it.

### 6d. What each flow leaves behind

| Tier | Files in the repository | Where it waits for a person |
|------|------------------------|-----------------------------|
| T0 | The card's hand-off only | Nowhere |
| T1 | PLAN, APPLY, and the restore point under `lab/restore/` | The human reads the APPLY afterwards |
| T2 | PLAN with `Approval: granted by ...` and a Reviews section where it is a pair, APPLY, restore point | Before the apply (approval), and after it (reading) |
| T3 | PLAN with `Executor: human`; APPLY only after the human ran it | Before everything (reading the runbook), and during it (the human acts) |

## 7. Day to day

- **Keep the tier table current.** When a system is added or a product changes, update its row. The human owns it.
- **Review the credentials map** whenever a credential is created or revoked.
- **Re-run the checks** on the repository before a review: `python3 -I -B <it-team folder>/tools/it-team/plancheck.py --dir runbooks`.
- **Keep the product skills current.** Each says when it was last checked against vendor documentation; re-check when you upgrade a product.
- **Look at the board.** `hermes kanban stats` shows cards per status and per assignee (GROUNDS C13).

## 8. Undoing it

From the outside in: stop creating cards; revoke the credentials at the products and remove their variables from the environment files; archive the board (`hermes kanban boards rm <slug>`; the `--help` text says the default "is to move it to boards/_archived/ so it's recoverable", GROUNDS C9); delete the profiles you created (`hermes profile delete <name>`, which per the documentation "stops the gateway, removes the systemd/launchd service, removes the command alias, and deletes all agent data", GROUNDS P11); uninstall the skills (`python3 -I -B install.py --target hermes --uninstall`); and, if you wish, delete the runbooks repository. Deleting a profile is not reversible: export what you need first.

None of the commands that create, archive or delete was run while writing this page.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
