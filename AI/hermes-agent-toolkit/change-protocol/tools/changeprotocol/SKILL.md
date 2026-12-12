---
name: change-protocol
description: Use when changing an agent setup. One change, one commit, one dated changelog entry, one rollback runbook.
---

# change-protocol: change an agent setup one recorded step at a time

This skill is a method for changing the setup an AI agent runs on: its
configuration, skills, scheduled jobs, services and the files they rely on.
Every change becomes **one git commit**, **one dated changelog entry** and, when
the change touches a system, **one rollback runbook**. A small checker confirms
that the records have the right shape. The goal is simple: anyone, including
you in six months, can read what changed, why, how it was checked and how to
undo it.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## When to use it

Use it whenever you change the setup: edit a config file, add, remove or edit a
skill, enable or stop a service or timer, change a permission, install or
upgrade something the agent depends on. Use it for every such change, small
ones included; the records are cheap, and a missing record is what hurts later.

Skip it for work that is not a change to the setup: answering a question,
reading files, drafting a document, running a read-only command.

## What you need

- A git repository for the setup (the proposed minimal structure is below). If
  the person has none, offer to create one; do not create it unasked.
- A `CHANGELOG.md` at the top of that repository, newest entry first.
- A `runbooks/` folder beside it.

That is all. The method does not require any other structure; a person may
keep more.

## The five rules

1. **One change, one atomic commit.** The message says what changed and why.
   Stage only your own files, by name (`git add path/one path/two`), never
   `git add -A` or `git commit -a`: other work in the folder is not yours to
   commit.
2. **One dated changelog entry per change, in the same commit,** newest first,
   with five fields: What, Why, Scope, Verification, Undo.
3. **Every change that touches a system ships a rollback runbook:** numbered
   steps, one command per step, runnable exactly as written with no decisions
   left to the reader. Prefer stopping or disabling over deleting; move things
   aside rather than remove them.
4. **Look before you leap.** Dry-run anything risky first. Ask a human before
   any destructive step. Rehearse the rollback once when that is feasible, and
   record what happened.
5. **Records are evidence.** Never record a change that did not happen, a check
   that did not run, or a result you did not see. A record that turns out to be
   wrong is not edited away: add a new entry that corrects it.

## The procedure

1. **Say what you are about to change, in one sentence,** and, if the person is
   present and the step is risky or destructive, wait for their go-ahead.
2. **Take a before-picture** where you can: read the file or setting you will
   change, so the Undo and the Verification are written from facts.
3. **Make the change.** Dry-run first if there is a dry-run.
4. **Verify it.** Run the real check (a status command, a test, reading the
   value back) and keep what it printed. Do not write the Verification field
   from expectation.
5. **Write the runbook** (if the change touches a system) from the template,
   then, when feasible, rehearse it: run its steps, confirm the setup is back,
   and restore the change. If the rehearsal fails, fix the runbook before you
   commit.
6. **Write the changelog entry** from the template and put it at the top of
   `CHANGELOG.md`, directly under any introduction and above older entries.
7. **Check the shape** of what you wrote (see the next section).
8. **Commit** the change's files, the entry and the runbook together, by name,
   with a message that says what and why.
9. **Report plainly:** what changed, what you verified, where the runbook is.
   Report a skipped check as skipped.

A change that happens outside the repository (a file under `~/.hermes`, a
service) cannot sit inside the commit itself. The commit then holds the record:
the entry, the runbook and any source files the repository keeps for that
change.

## Entry format

Copy `{{CP_ROOT}}/tools/changeprotocol/templates/changelog-entry.md` to the top of
`CHANGELOG.md` and fill in every field:

```
## 2026-12-12 - Short title
- **What:** the change itself, in a sentence or two
- **Why:** the reason; what was wrong or missing
- **Scope:** what this touches, and what it deliberately does not touch
- **Verification:** only checks that really ran, each with its real result
- **Undo:** a path such as runbooks/name.md, or numbered steps each with a `command`
```

The heading separator may be ` - `, an en dash or an em dash. A field's value
may continue on following lines. `<!-- ... -->` comments are ignored.

## Runbook format

Copy `{{CP_ROOT}}/tools/changeprotocol/templates/rollback-runbook.md` to
`runbooks/<name>.md`. A runbook has a `# ` title, a `## Steps` section and a
`## Confirm` section. Each step is a number, a sentence and one fenced code
block that holds exactly one command line:

````
# Roll back: reply_length set to detailed

## Steps

1. Put the earlier value back.

   ```
   sed -i 's/^reply_length: detailed$/reply_length: short/' ~/agent-setup/prefs.yaml
   ```

## Confirm

Run `grep -n '^reply_length' ~/agent-setup/prefs.yaml`. It prints `3:reply_length: short`.
````

A step holds one command: no `&&`, no `||`, no `;` outside quotes. A pipeline
(`a | b`) counts as one command. If a step needs two commands, make it two
steps.

## Check the shape

```
python3 -I -B {{CP_ROOT}}/tools/changeprotocol/chgcheck.py --kind changelog CHANGELOG.md
python3 -I -B {{CP_ROOT}}/tools/changeprotocol/chgcheck.py --kind runbook runbooks/name.md
python3 -I -B {{CP_ROOT}}/tools/changeprotocol/chgcheck.py --kind entry entry-draft.md
```

`--kind changelog` checks a whole changelog, `--kind runbook` checks runbooks,
and `--kind entry` checks a file that holds exactly one entry. The checker
prints `PASS <path>` or one `FAIL <path>:<line>: <RULE>: <message>` per problem,
then `RESULT: OK` or `RESULT: INVALID`. Exit status: 0 all valid, 1 at least one
file invalid (an empty file is invalid), 2 bad usage or unreadable input.

The checker looks at **shape only**. It never runs a command and never decides
whether a command is real or safe, whether a Verification really ran, or
whether an Undo would work. Those are your responsibility, and the reason for
rule 4. `PASS` means the record is well formed, not that it is true.

A worked, fictional example (a changelog with four entries, one of which
corrects an earlier mistake, and two runbooks) is in
`{{CP_ROOT}}/tools/changeprotocol/example/` when the installer copied it.

## What not to do

- Do not record a change that did not happen, or a check that did not run.
- Do not rewrite an old entry to fix it; add a new entry that says what was
  wrong and what is right.
- Do not write a runbook step that needs a decision ("delete the right one").
  Make the step name the exact path or command.
- Do not delete where you can move aside or disable.
- Do not put secrets (keys, tokens, passwords) in an entry, a runbook, a commit
  message or a command. Name the variable or file that holds them instead.
- Do not run a destructive step without the person's say-so.
- Do not stage other people's files, and do not push or publish unless the
  person asks.
- Do not treat `RESULT: OK` as proof that the change is safe or correct.
