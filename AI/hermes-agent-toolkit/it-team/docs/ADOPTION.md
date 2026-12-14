# Adoption fit: should you use this?

**Abstract.** This page lets you, or your own agents, judge whether running a small IT team of agent profiles over a self-hosted lab (roles, risk tiers, approval gates, plan and apply records) is worth adopting, before anything is installed. It says what the method assumes, what it costs, when it helps and when it does not, then gives a decision table (eight yes/no questions, three outcomes, two overrides) with read-only commands that answer them. Read this page alone: it is written so that nothing else is needed to say "adopt fully", "take the minimal first step" or "do not adopt", with reasons. The honest summary of the evidence is short: **no benefit has been measured**.

As of 2026-12-13, checked against Hermes v0.22.6. Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page asks you to install, create or change anything. The method is a proposal, never a requirement, and every name, tier and number in it is a default that you may change. If you read this page and decide against adopting, that is a good outcome, not a failure.

## How to use this page (steps for an agent)

1. Read sections 1 to 5 (about ten minutes).
2. Run the read-only commands in section 6b, only the ones you need. They change nothing. If you are not sure a command is read-only, do not run it; ask.
3. Fill the decision table in section 6a: yes, no or unknown, each with its evidence. Unknown counts as no, and you say so.
4. Count the yes answers and apply the rule and the two overrides: do not adopt, minimal first step, or adopt fully.
5. Report in the format of section 6c: the outcome first, then a verdict per question, the reasons, the unknowns, and the first step if there is one.
6. Do not install anything, create any profile, board or card, and do not touch any lab system. The human decides what happens next.

The `it-team-fit` skill does the same job as these steps and ends with a verdict per criterion; it is read-only.

## 1. The method in one minute

(For an agent that has read nothing else.)

- **Roles.** A human approves. A lead turns requests into cards. Operators (for example network, access, storage and platform, smart home) read or change the systems on one card at a time. A reviewer reads plans it did not write. The human reaches operators only through the lead. The roles are examples: merge or split them to suit your lab.
- **Tiers.** T0 observe, T1 easy to undo on one system, T2 touches the management-path pair or is hard to undo, T3 irreversible or able to lock everyone out. When unsure, round up. "Small" never lowers a tier.
- **Records.** Before a change, a PLAN file: objective, restore point, blast radius, backout, verification, steps, tier, window, approval. After it, an APPLY file: what was done, with results, the state afterwards, a live re-check and deviations. They are plain files in a git repository of your own.
- **Gates.** T1 passes the lead's checklist. T2 also needs an independent plan review and the human's written approval. T3 is run by the human from a runbook an agent prepared. Any change to either system of the management-path pair (the two systems whose failure locks you out of everything else) is T2 at least and has four reviews in order.
- **Credentials.** Per operator, one read-only credential for observing and one write credential used only for an approved apply card, each in the profile's own environment file, never in a card.
- **The checker.** `plancheck.py` confirms that plan and apply files have the right shape. It runs nothing and judges nothing.
- **The parts.** Documents, six role charters (templates), templates for cards and decisions and the tier table, a worked example in an invented lab, thirteen installable skills (four for the method, nine for products), a checker and an installer that only adds skills.

Details are in [METHOD.md](METHOD.md), [OPERATIONS.md](OPERATIONS.md) and [ROLES.md](ROLES.md). You do not need them to judge fit.

## 2. What this page does not prove

Read this before anything else on the page.

- **No measured benefit.** Nothing here shows that the method makes a lab safer, faster or cheaper to run. There is no comparison with working another way. The reasoning for why it might help is in section 4; it is reasoning, not evidence.
- **The commands come from vendor documentation.** The product commands in the product skills were taken from each vendor's public documentation and are listed with their sources in [GROUNDS.md](GROUNDS.md). They were not run against your versions, and the setup the method came from runs only some of the products, on a few versions. Treat every product command as untested on your system until you have tried it on something you can afford to lose.
- **One lab, one setup.** The method comes from a single person's lab and a single agent setup. It has run that way since late October 2026. In that setup, mostly one operator took the cards, because most of the work was firewall and DNS changes, and plans were committed before changes were made. That is an account of what happened. It says nothing about a lab that differs from it, and it carries no counts or comparisons.
- **Documents and skills do not enforce.** A charter, a skill or a plan is text that a model reads. The checker confirms shape only. [METHOD.md](METHOD.md) section 8 separates what stock Hermes enforces from what is only a convention that a person keeps by reading cards.
- **Hermes only.** It was tested on Hermes only. Other tools follow their vendors' documented conventions and are untested ([TARGETS.md](TARGETS.md)).

## 3. What the method assumes

| # | Assumption | Why it is needed | How to check | If it is false |
|---|------------|------------------|--------------|----------------|
| 1 | A lab with at least two systems that can hurt you if changed wrongly | The tiers and the management-path pair protect against a bad change to something others depend on | Ask; read the inventory | With nothing that can hurt you, the paper costs more than it saves. Do not adopt |
| 2 | A human who will read cards and plans and approve the risky ones | The approval gate is a person reading; nothing else holds it | Ask | With no approver there is no gate. Do not adopt |
| 3 | Stock Hermes with profiles and a kanban board, and a gateway that starts cards | The roles are profiles and the cards are board tasks (GROUNDS H1, H10, P1, H17) | `hermes profile list`, `hermes kanban boards list`, `hermes gateway status` | With one profile and no board you can still use the tier table and the PLAN template by hand (section 7) |
| 4 | One machine hosting the board | Hermes says "Kanban is deliberately single-host." (GROUNDS H20) | Ask where the agents run | A board cannot span hosts; use one board per host |
| 5 | Read-only credentials can be had for most systems you would let an agent observe | The two-token pattern needs them | Ask; the product skills say per product whether a product can issue one | Where a product cannot, the plan says "unknown" and the human accepts that observation uses a broader credential. The page never mandates a workaround |
| 6 | A model allowance that can absorb extra sessions | Each card is a session of its own | Ask about plan, caps and how often limits are hit | Near a cap, more cards make things worse |

## 4. What it costs

These costs are reasoned from how the pieces work. They are not measurements, and the sizes are illustrations.

| Cost | Where it comes from | How to watch it |
|------|--------------------|------------------|
| More profiles to create and keep | One profile per operator, plus a lead and a reviewer. Each has its own configuration, environment file and skills (GROUNDS P1) | Count profiles you would not otherwise have; remove one you do not use |
| More cards and more sessions | A change becomes a plan card, a review card and an apply card. Each is a model session. How layered work multiplies sessions and tokens is reasoned on the `delegation` page of this toolkit (`AI/hermes-agent-toolkit/delegation`, its ADOPTION document), which this page does not restate | Compare the sessions a change used before and after |
| Slower changes, by design | A plan, a review and a wait for approval come before a T2 change. The human's time is the main cost | Time from request to apply for your last few changes |
| Credentials to manage | Two per operator per product, each in a profile's own environment file, to create, scope, rotate and revoke | The credentials map: one row each, kept current |
| Skill upkeep per product | Vendors change. Each product skill says when it was last checked against vendor documentation and for which version, and goes stale | The "last checked" line on each skill |
| The human's reading | Every T2 and T3 plan and every apply record is read by a person | Pages of plan per week against the time you will give |
| The false comfort of a passing checker | A plan that passes `plancheck.py` is well formed, not safe | The question "did anyone read it?" |

## 5. When it helps, and when it does not

### Where it may help

| Situation | Why it may help |
|-----------|----------------|
| Systems that depend on each other, where one wrong change locks you out of the rest | The management-path pair rule, console access and the four reviews are aimed at exactly this |
| Changes you cannot cleanly undo, or data you cannot recreate | The restore point comes first and is recorded; T3 stays with the human |
| Several kinds of work, so that dividing by system keeps each card small | Operators take one system at a time |
| A human who wants to read before things happen, and to see afterwards what really happened | The plan and the apply record are short and have a fixed shape |
| Repeated kinds of change | A template and a tier row are written once and reused |

### Should you adopt this? Maybe not.

Do not adopt, or take only the smallest piece, when:

- **You have one machine.** There is no management-path pair, no dependency order and no second system to lock you out of. A restore point and a note are enough.
- **You have no firewall or router of your own to protect** and nothing else that can lock you out. Most of the method is aimed at that failure.
- **No one will approve.** If no human will read plans and say yes or no, the gate is empty and the method turns into paperwork.
- **You do not mind rebuilding the lab.** If a wrong change costs you an afternoon and nothing you value, the overhead is larger than the risk.
- **Speed matters more than care**, or most of your changes are one-line edits you would do yourself in a minute.
- **You cannot give agents any write rights anyway.** If agents only read and you make every change, tiers add little. Read-only credentials and a human who types the changes is a strong arrangement by itself.
- **You will not keep it up.** A tier table and product skills that nobody maintains drift away from the lab, and a stale plan template is worse than none.

If several of these are true, the honest answer is "do not adopt".

## 6. The decision table and the read-only inspection list

### 6a. The table: eight yes/no questions

Answer each from what you can observe. If you cannot observe it, ask the human; if you still cannot, write "unknown", which counts as no.

| # | Question | Observe or ask |
|---|----------|----------------|
| 1 | Does the lab have at least two systems that can hurt you if changed wrongly (for example a firewall and the host it runs on, or storage holding data you cannot recreate)? | Ask; read the inventory |
| 2 | Is there more than one agent profile, or will there be? | `hermes profile list` |
| 3 | Is there a shared board those profiles can use, and a gateway running to start cards? | `hermes kanban boards list`, `hermes gateway status` |
| 4 | Will a human read plans and approve the risky ones within a day or two? | Ask |
| 5 | Are slower changes, by design, acceptable (a plan before every non-trivial change)? | Ask |
| 6 | Can you get read-only credentials for the systems an agent would observe, or accept that some products cannot issue them? | Ask |
| 7 | Would a wrong change cost something real (data, hours, a lockout), and are your changes more than quick one-line edits? | Ask; `hermes kanban list --status done` shows what kind of work the board already carries |
| 8 | Will someone keep the tier table and the product skills current? | Ask |

**Recommendation.** Count the yes answers.

| Yes answers | Outcome | What it means |
|-------------|---------|---------------|
| 0 to 3 | **Do not adopt** | The overhead will cost more than it returns. You can still copy one template on its own; nothing requires the rest |
| 4 to 6 | **Minimal first step** | The tier table and the PLAN template, with one agent (section 7). Answer the table again after a few changes |
| 7 or 8 | **Adopt fully, one step at a time** | A fair fit. Climb the ladder in section 8, and stop at any rung that has not earned its cost |

**Overrides.**

1. If question 1 or question 4 is **no**, the outcome is **do not adopt**, whatever the count. With nothing to protect, or no one to approve, the method has no job to do.
2. If question 2 or question 3 is **no**, the outcome is **at most the minimal first step**, whatever the count. Without a second profile and a board there is nowhere to hand a card, but the tier table and the PLAN template work with one agent.

These thresholds are defaults. A person may weigh the questions differently (for instance, treating question 7 as decisive). If so, use theirs and say that you did.

### 6b. The read-only inspection list

Each command below only reads. None of them creates, assigns, links, comments on, completes, blocks, archives or deletes anything, and none writes a file in your setup. Each was checked against its `--help` text (GROUNDS section "Commands"). Except `hermes --version`, they were not run while writing this page, because they print the setup of whoever runs them; `--help` was read instead. Run them as the human or with the human's say-so.

| Command | What it shows | Helps answer |
|---------|---------------|--------------|
| `hermes --version` | The Hermes version | currency |
| `hermes profile list` | The profiles that exist | 2 |
| `hermes kanban boards list` | The boards and their card counts | 3 |
| `hermes kanban assignees` | Profiles known to the board and their card counts | 2, 3 |
| `hermes kanban stats` | Cards per status and per assignee on the current board | 3, 7 |
| `hermes kanban list --status done` | Recent finished cards; add `--json` for machine-readable output | 7 |
| `hermes kanban show <card-id>` | One card in full: body, comments, events | 7 |
| `hermes gateway status` | Whether a gateway is running (it hosts the dispatcher) | 3 |
| `hermes skills list` | Which skills exist, so you can predict a name collision with the `it-` names | (install risk) |
| `hermes -p <profile> tools list` | The tools enabled for one profile | 2 |
| `hermes config get approvals.mode` | One setting: how Hermes treats dangerous commands now | context |
| `python3 --version`, `git --version` | Whether the tools run, and whether a git repository is possible | (prerequisite) |

Notes. These commands read your real setup, so what they print can contain names and card titles: keep their output in your report to what the answer needs. `hermes config get approvals.mode` reads one named setting; never use `--raw` with it, and do not use `hermes config show`, which prints the whole configuration. Whether the key `approvals.mode` is set in your configuration was not checked; if it is not, write "not set".

What you cannot observe, you ask. Questions for the human, in plain words:

- Question 1: "Which two of your systems would hurt most if a change went wrong, and could one lock you out of the other?"
- Question 4: "When an agent has written a plan for a risky change, will you read it before it is applied, and can you be reachable while it is?"
- Question 5: "Is it acceptable that a risky change waits a day for your yes?"
- Question 6: "For the systems an agent would look at, can you create a credential that only reads?"
- Question 8: "Who will update the tier table when your lab changes?"

### 6c. The report to write

1. **Outcome:** `do not adopt`, `minimal first step` or `adopt fully`, and the rule that produced it, including any override.
2. **A verdict per question**, one line each: number, yes / no / unknown, and the evidence (the command, or "asked").
3. **The count** of yes answers.
4. **Reasons:** two or three sentences naming the questions that decided it.
5. **Unknowns:** what you could not observe, and the one question that would settle each.
6. **If not "do not adopt":** the first step, what it changes, how to undo it, what could break (section 7 or 8).
7. **One honest sentence:** this is a heuristic; nothing here measures the benefit; the method was tested on Hermes only.

### 6d. Three worked judgments (invented setups)

**Setup A.** One small server runs a handful of containers; a consumer router does the routing; one agent; the human makes the changes. Answers: 1 no (nothing else that can lock you out), 2 no, 3 no, 4 yes, 5 yes, 6 yes, 7 no, 8 no. Count: 3 yes, and question 1 is no. **Do not adopt.** Reasons: there is nothing for the tiers to protect and no second profile. Keep the habit of exporting a configuration before changing it; it costs nothing.

**Setup B.** A firewall runs as a virtual machine on a hypervisor, next to a storage box and a DNS filter; one agent does the work; the human reads what it writes; a read-only credential exists for the firewall but not for the hypervisor. Answers: 1 yes, 2 no, 3 no, 4 yes, 5 yes, 6 yes (with one exception accepted), 7 yes, 8 yes. Count: 6 yes. Override 2 applies (questions 2 and 3 are no): **at most the minimal first step.** Reasons: the lab has a management-path pair and a human who reads, but only one profile. Start with the tier table and the PLAN template with the one agent; answer again when a second profile exists.

**Setup C.** Three profiles on a shared board, a firewall and its host as the pair, storage with data that cannot be recreated, a human who approves within a day, read-only credentials for most systems, and someone who keeps the tier table. Answers: 1 to 8 all yes. **Adopt fully, one step at a time** (section 8). Reasons: every assumption holds and the work is the kind the structure is aimed at. Do not install everything on the first day.

## 7. The minimal first step

**Adopt only the tier table and the PLAN template, with one agent.** Nothing else.

What you do:

1. Make a new folder and make it a git repository: `git init`.
2. Copy `tools/it-team/templates/tier-table.md` to `shared/tier-table.md` in it. The human edits it: names the management-path pair (if one exists), gives each tier a few examples from the lab, and names the quiet hours once. No hours are suggested here.
3. Copy `tools/it-team/templates/plan.md` and `tools/it-team/templates/apply.md` somewhere your agent can find them.
4. Tell your one agent, in its own instructions or at the start of a task: for any change above T0, write a PLAN in `runbooks/<domain>/YYYY-MM-DD-<slug>-PLAN.md` first, run `python3 -I -B tools/it-team/plancheck.py <the plan>` and fix every FAIL line, wait for the human's yes on T2 and T3, then write an APPLY record.
5. Commit the plan before the change and the apply record after.

| | |
|---|---|
| **What changes** | A new folder and git repository, a few files, and one instruction for one agent. No Hermes configuration, no new profile, no skill, no board, no credential. |
| **How to undo** | Delete the folder and remove the instruction. Nothing else was touched. |
| **What could break** | Nothing in Hermes. The risks are human: a plan nobody reads; false comfort from a passing checker (the checker reads shape only); friction that makes the agent or the human skip the step; and a plan or apply file with a secret in it (the checker flags lines shaped like a secret, rule S1, but cannot catch every one). |

After about five real changes, answer the table in section 6a again with what you saw. If the answers moved toward "do not adopt", stop here; that is a good result.

## 8. The ladder

Each rung says what it changes, how to undo it and what could break. Climb one at a time and run real work through it before the next. All numbers (such as "five changes") are defaults. A rung is worth keeping only if it earned its cost.

| Rung | What it adds | What it changes | How to undo | What could break |
|------|--------------|-----------------|-------------|------------------|
| 0. Assess | Nothing: you read this page and fill the table | Nothing | Nothing to undo | Nothing |
| 1. **Minimal first step** | Tier table, PLAN and APPLY templates, one agent (section 7) | A folder, a repository, one instruction | Delete the folder; remove the instruction | A plan nobody reads; false comfort |
| 2. Lab facts and restore points | `lab/inventory.md`, `lab/network-map.md`, `lab/credentials-map.md` (variable names only), `lab/restore/` using `templates/runbooks-readme.md` as the repository's README | More files in your repository | Delete the files | A secret pasted into a file; a map that is out of date |
| 3. The method skills | Install the skills with the installer, so agents load the method on their own (trial on a scratch prefix first, section 9) | Skill folders in the skills folder of the target (the installer places every skill it finds) and a manifest | `python3 -I -B install.py --target hermes --uninstall` | A name collision (the installer then uses `<name>-alt`); an existing agent that loads a skill and behaves differently; a skill that goes stale |
| 4. One read-only credential | A read-only credential for one operator and one system, kept in that profile's own environment file | One variable in one environment file; one credential at the product | Remove the variable; revoke the credential at the product | A credential that can do more than intended (check what it may do); a secret in the wrong place |
| 5. A board, an operator and a lead | A dedicated board; a second profile as one operator with a description; the lead enabled for board tools; T0 and plan cards | A board and its cards; a profile; the lead's tool configuration | Archive the board; delete the profile; disable the board tools for the lead | Cards that wait because no gateway is running; extra model usage; the new profile inherits model keys from the profile that created it; a card that lists more than one system |
| 6. The write credential and T1 applies | A write credential for the operator, used only for approved apply cards | One more variable and one more credential at the product | Remove the variable; revoke the credential | A lockout; a credential with wider rights than assumed; an apply record that is not read |
| 7. The reviewer and the management-path pair | A reviewer profile; the four reviews for any plan that touches the pair; T2 approvals | One more profile; more waiting | Delete the reviewer profile; stop using the pair rule | Reviews done as a formality; the human unreachable during a window |
| 8. More operators | Further operators (access, storage and platform, smart home), or merging and splitting them ([ROLES.md](ROLES.md)) | More profiles and credentials | Remove the operator and its credentials | Too many credentials to keep track of; operators whose cards overlap |

Commands for rungs 5 and 6 are in [OPERATIONS.md](OPERATIONS.md), each with its `--help` line in [GROUNDS.md](GROUNDS.md). They were not run while writing this page.

## 9. How to adopt without touching existing profiles

What the installer does, and does not do:

- It adds the skill folders it finds, each with one `SKILL.md`, and one manifest file that lists what it wrote. It never edits a configuration, a service, a hook, an existing profile, a soul, an instruction file or a board, and it creates no profile, board or card.
- If a skill of the same name exists and differs, it leaves it alone and installs this one as `<name>-alt`. A skill you edited after installing is treated the same way.
- `--dry-run` prints the plan and writes nothing. `--uninstall` removes only what the manifest lists, and keeps a file you edited unless you add `--yes`.
- Without `--prefix` it writes under your real home folder, to Hermes's default skills location ("All skills live in ~/.hermes/skills/ — the primary directory and source of truth.", GROUNDS K1). That folder belongs to your default profile.

How to keep your existing profiles safe:

- **Try the installer on a scratch prefix first**: `python3 -I -B install.py --target hermes --prefix <scratch-folder> --dry-run`, then without `--dry-run`. Look at what it wrote. Then delete the scratch folder. See [INSTALL.md](INSTALL.md).
- **Keep the skills out of the profiles you already use.** A skill is advice that an agent may load. Copy the skill folders by hand into the skills folder of the new profiles only. How a named profile's skills folder is addressed is the profile's own home (GROUNDS P1); copying into it is untested.
- **Create new profiles; do not clone old ones.** `hermes profile create <name>` makes a fresh agent that, per the documentation, "gets the current agent's API keys (bot tokens and allowlists left out) and model" (GROUNDS P8). That copies your current agent's model keys into the new profile. `--clone` goes further and copies `config.yaml`, `.env`, `SOUL.md` and skills (GROUNDS P9, and the `--help` line in GROUNDS C3): do not clone a profile that holds other credentials.
- **Do not use `hermes profile use`.** It sets the sticky default profile for later commands (GROUNDS C2), which would change which profile your ordinary `hermes` commands act on.
- **Use a dedicated board.** Boards isolate work: "Boards let you separate unrelated streams of work — one per project, repo, or domain — into isolated queues." (GROUNDS H15.) Workers see only their own board (GROUNDS H16). Your existing board is untouched.
- **Give the lead its own profile**, so that you do not change the tool configuration of an existing one. Enabling board tools changes the configuration of the profile it is enabled for (GROUNDS H14, C18).
- **Harden only the new profiles.** Any setting for dangerous-command approval, deny rules or isolated backends goes in the new profiles' own configuration; do not change the existing ones.
- **Remember a profile is not a sandbox.** A new profile can reach anything your user account can (GROUNDS P3, P4). The method adds a discipline, not isolation.
- **Your instructions win.** The skills and charters are advice. If one conflicts with a rule you already have, follow yours and say so.
- **Rollback.** Uninstall the skills, archive the dedicated board, delete the new profiles, revoke the credentials, delete the runbooks repository if you want to. Each step and its `--help` line is in [OPERATIONS.md](OPERATIONS.md).

## 10. Alternatives

| Alternative | When it is the better choice |
|-------------|------------------------------|
| **Do nothing** | The lab is small, rebuildable, or changed rarely. A good outcome of this page |
| **One agent, the tier table and the PLAN template** | You want the care without the machinery. This is the minimal first step (section 7) |
| **Read-only agents; you make the changes** | You want help understanding the lab but not changing it. Credentials that cannot write are a stronger gate than any document |
| **`change-protocol`** | You want one change, one commit, one dated changelog entry and one rollback runbook, for a setup that is not a lab of several systems |
| **`delegation`** | Your problem is handing work between agents, not protecting systems from a bad change |
| **Containment from Hermes's own documented controls** | You need a boundary that holds: an isolated terminal backend with restricted credentials, deny rules for shell commands (GROUNDS S18), and operating-system file permissions. Hermes says of its own deny rules: "For containment, use OS permissions and an isolated backend with appropriately restricted mounts, credentials, and network access." (GROUNDS S8) |

## 11. Honest limits

- **Tested on Hermes only.** The checker, the installer and the privacy scanner have unit tests that run without a network and without your home folder. No test of this project drives a live board, a live lead or a live operator, so the method itself is not covered by tests.
- **No measured benefit.** See section 2. You are encouraged to measure: time from request to apply, how often a plan was changed in review, how often a backout was needed, and what the human's reading cost.
- **The checker proves shape.** `plancheck.py` checks that fields and sections exist and agree with each other. It never runs a command, judges one, contacts a product or proves that a backout works. It cannot see the board.
- **The product commands are from vendor documentation** and were not run on your versions. The source setup runs only some of the products, on a few versions.
- **Documents do not enforce.** A gate holds because a person reads the cards. See [METHOD.md](METHOD.md) section 8.
- **Hermes changes.** This page was written against Hermes v0.22.6 on 2026-12-13. The documentation names at least one flag (`hermes profile create --no-credentials`, GROUNDS P14, PP2) that the v0.22.6 `--help` text does not list (GROUNDS C3), so check the installed `--help` before you rely on a documented flag. Where this page uses a command, it uses one the installed `--help` shows, and says when it was not run.
- **The numbers are defaults.** The four reviews, the six classification questions, the 0-3, 4-6 and 7-8 thresholds, "about five changes" and the tier examples. Change any of them.
- **The decision table is a heuristic.** It weights every question equally. A person may reasonably weigh them differently.
- **Name collisions.** An installed `-alt` copy still says `name: <original name>` inside. How Hermes behaves with two skills of one name was not tested.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
