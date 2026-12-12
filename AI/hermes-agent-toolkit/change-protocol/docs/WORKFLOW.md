# The change-protocol method, step by step

**Abstract.** Make every change to your agent setup one git commit that also
carries a dated changelog entry and, when the change touches a system, a
rollback runbook. Verify with a check that really ran, record what it printed,
and write the undo so that a stranger could run it without thinking. When a
record turns out to be wrong, add a new entry; never edit the old one. A small
checker confirms the shape of your records; it cannot confirm that they are
true.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Why bother

An agent setup changes in many small ways: a setting, a skill, a timer, a
permission. Each change is easy to make and easy to forget. Weeks later
something behaves differently and nobody can say what changed, why, whether it
was checked, or how to put it back. The method costs about a minute per change
and answers those four questions in advance.

## The minimal structure

Three things, all of them ordinary:

- **A git repository for the setup.** It may hold copies of your config files
  and skills, or only the records; what matters is that every change has a
  commit.
- **A `CHANGELOG.md`** at the top of that repository, newest entry first.
- **A `runbooks/` folder** with one Markdown file per rollback.

This is a proposal, not a requirement. Keep your own layout if you have one;
the checker reads only the files you name.

## The five rules

### 1. One change, one atomic commit

A commit is *atomic* when it holds exactly one change and nothing else, so
that undoing the commit undoes the change. The message says what changed and
why, for example `Add the summarize-notes skill: weekly notes summaries`.

Commit only your own files. Name them (`git add CHANGELOG.md
runbooks/summarize-notes-skill.md skills/summarize-notes`), and avoid
`git add -A` and `git commit -a`, which sweep in whatever else is lying around,
including another person's or another agent's half-finished work.

Some changes happen outside the repository: a file under `~/.hermes`, a
service, a timer. They cannot sit inside the commit. The commit then holds the
record of the change (the entry, the runbook, and any source files the
repository keeps for it).

### 2. One dated changelog entry per change, in the same commit

Each entry has a heading with an ISO date (`YYYY-MM-DD`) and a short title, and
five fields:

| Field | Holds |
|-------|-------|
| **What** | The change itself, in a sentence or two. |
| **Why** | The reason: what was wrong or missing. |
| **Scope** | What it touches, and what it deliberately does not touch. |
| **Verification** | Only checks that really ran, each with its real result. |
| **Undo** | A path to a runbook, or numbered steps each with a command. |

Entries go newest first, so the top of the file is the latest state. The entry
is committed with the change it describes, so the history and the changelog
cannot drift apart.

### 3. A rollback runbook for every change that touches a system

A *runbook* is a short document of exact steps. Yours is a rollback runbook:
how to put things back. It must be executable verbatim with zero decisions:
numbered steps, one command per step, every path written out. If a step needs
the reader to choose ("delete the right file"), the author has not finished.

Prefer stopping or disabling to deleting. Move a file aside instead of removing
it; stop a service instead of uninstalling it. A rollback that destroys things
is a second change that needs its own rollback.

### 4. Look before you leap

- **Dry-run first** for anything risky: a preview mode, a copy, a test
  environment.
- **Confirm destructive steps with a human** before running them. An agent that
  cannot ask should stop and say so.
- **Rehearse the rollback once** when that is feasible. A runbook that has
  never been run is a guess. The worked example below shows what a rehearsal
  catches.

### 5. Records are evidence

Never record a change that did not happen, a check that did not run, or a
result you did not see. A record that turns out to be wrong is not edited
away: add a **new** entry that says what was wrong and what is right. The old
entry stays as written, so a reader can see both what was believed and when it
was corrected. (Runbooks are working documents: fix one when it is wrong, and
say so in a new entry.)

## One change from start to finish

The fictional example in
[`tools/changeprotocol/example/CHANGELOG.md`](../tools/changeprotocol/example/CHANGELOG.md)
follows a small personal setup in `~/agent-setup`. Every date, name and file in
it is invented; the commands in it were run on a throwaway copy, and the
results quoted are what they printed. Here is its 2026-03-02 change, the
addition of a skill, in the order you would do it.

1. **Make the change.** Copy the skill into the Hermes skills folder.

   ```
   cp -r ~/agent-setup/skills/summarize-notes ~/.hermes/skills/summarize-notes
   ```

2. **Verify it,** and keep what it printed.

   ```
   hermes skills list | grep summarize-notes
   ```

   A row appeared showing `summarize-notes` as `local` and `enabled`. That
   sentence, not the expectation, goes in the Verification field.

3. **Write the runbook** at `runbooks/summarize-notes-skill.md` (from the
   template, see below), then **rehearse it**: run its steps, confirm the skill
   is gone from the list, and move the skill back.

4. **Write the entry** at the top of `CHANGELOG.md`:

   ```
   ## 2026-03-02 - Add the summarize-notes skill
   - **What:** Copied `skills/summarize-notes/` from the setup repo into `~/.hermes/skills/summarize-notes`, so Hermes can load it.
   - **Why:** I summarize the same notes folder every week and wanted the steps written down once.
   - **Scope:** One new folder in the Hermes skills folder. Nothing existing was changed or removed.
   - **Verification:** `hermes skills list | grep summarize-notes` printed a row showing `summarize-notes` as `local` and `enabled`.
   - **Undo:** `runbooks/summarize-notes-skill.md`
   ```

5. **Check the shape** of both records. (The paths assume the installer's
   default folder; see [INSTALL.md](INSTALL.md).)

   ```
   python3 -I -B ~/.local/share/change-protocol/tools/changeprotocol/chgcheck.py --kind changelog ~/agent-setup/CHANGELOG.md
   python3 -I -B ~/.local/share/change-protocol/tools/changeprotocol/chgcheck.py --kind runbook ~/agent-setup/runbooks/summarize-notes-skill.md
   ```

6. **Commit by name.**

   ```
   git -C ~/agent-setup add CHANGELOG.md runbooks/summarize-notes-skill.md skills/summarize-notes
   git -C ~/agent-setup commit -m "Add the summarize-notes skill: weekly notes summaries"
   ```

### The mistake, and its correction

In the example, the rollback was *not* rehearsed on 2026-03-02. Two weeks later
the author ran it once, as rule 4 asks. Its first step moved the skill into a
`parked/` folder that did not exist, and the command stopped with
`No such file or directory`. The 2026-03-02 entry had pointed at a runbook that
did not work.

The fix follows rule 5. The old entry is left untouched. A new entry, dated
2026-03-16, says what was wrong (a missing first step), what changed (one
runbook), and how that was verified (the corrected steps were run, the skill
disappeared from the list, and it came back when moved back). The runbook gained
a step: `mkdir -p ~/agent-setup/parked`. Read the newest entry in the example to
see the finished record.

## Writing a good entry

- **Title:** the change, not the person: "Add the summarize-notes skill", not
  "Fixed stuff".
- **Why:** the reason that will still make sense in a year. "The summaries left
  out the reasons" beats "improvement".
- **Scope:** include what you *did not* touch; it is the part a later reader
  most wants to know.
- **Verification:** the command and what it printed. If you could not verify
  something, say so; an honest "not verified" is better than a confident gap.
  Do not write a check you did not run.
- **Undo:** a path to a runbook for anything with more than a step or two;
  otherwise numbered steps, each with its command in backticks.
- **No secrets.** An entry is meant to be read, shared and committed. Name the
  variable or file that holds a key; never the key.

## Writing a good runbook

Start from `tools/changeprotocol/templates/rollback-runbook.md`. The shape:

````
# Roll back: <what was changed>

## Steps

1. <what this step does>

   ```
   <exactly one command>
   ```

## Confirm

<how to see that the rollback worked: a command and what it should print>
````

- The title says what the runbook undoes.
- Each step has a number, one sentence and **one** fenced block holding **one**
  command line. Comment lines (starting with `#`) and blank lines inside the
  block do not count as commands.
- A pipeline such as `hermes skills list | grep -c summarize-notes` is one
  command. Chains with `&&`, `||` or `;` are two commands and must be two steps.
- Write full paths. A step that depends on the folder you happen to be in is a
  decision left to the reader.
- `## Confirm` says how to see the rollback worked. Say what a good result
  looks like, including surprises: `grep -c` exits with status 1 when it finds
  nothing, which is expected in the worked example's confirm step.
- If you cannot write the rollback as exact commands (the change is not
  reversible, or needs a person), say that plainly in the runbook and in the
  entry's Undo field instead of pretending.

## What the checker checks

```
python3 -I -B tools/changeprotocol/chgcheck.py --kind {entry|runbook|changelog} PATH [PATH ...]
```

(Run from the `change-protocol` folder as shown; after installing, the checker
is at `~/.local/share/change-protocol/tools/changeprotocol/chgcheck.py` by
default.) Use `--kind entry` for a file with exactly one entry, `--kind changelog` for a
whole changelog, `--kind runbook` for runbooks. Each file prints `PASS <path>`
or one `FAIL <path>:<line>: <RULE>: <message>` per problem; the last line is
`RESULT: OK` or `RESULT: INVALID`. Exit 0: every file valid. Exit 1: at least
one invalid (an empty file is invalid). Exit 2: bad usage or unreadable input,
and nothing is checked. The rules:

| Rule | Kind | What it requires |
|------|------|------------------|
| E1 | entry, changelog | Heading `## YYYY-MM-DD - title`; the date is a real calendar date; the separator is ` - `, an en dash or an em dash; the title is not empty. |
| E2 | entry, changelog | Each of What, Why, Scope, Verification and Undo appears exactly once as `**Name:**`, with a non-empty value. A value may continue on following lines. |
| E3 | entry, changelog | The Undo value contains a path ending in `.md` under a `runbooks/` folder, or at least one numbered step that contains a backticked command. |
| E4 | entry, changelog | An entry file holds exactly one entry; a changelog holds at least one. |
| C1 | changelog | Entries are in non-increasing date order: newest first. |
| C2 | changelog | Text before the first `## ` heading is allowed; any later `## ` heading that is not an entry heading is a failure. |
| R1 | runbook | A `# ` title line. |
| R2 | runbook | `## Steps` and `## Confirm` sections, each non-empty. |
| R3 | runbook | `## Steps` holds at least one numbered item, numbered 1, 2, 3 in order. |
| R4 | runbook | Each numbered step holds exactly one fenced code block, with exactly one line that is neither blank nor a comment. |
| R5 | runbook | That line has no `&&`, no `\|\|` and no `;` outside quotes. A pipeline is allowed. A trailing backslash (a command continued on the next line) fails. |

HTML comments (`<!-- ... -->`) are ignored outside code blocks, and the
unfilled templates fail by construction: they have an invalid date, empty
fields and empty steps, and there is no rule that looks for placeholder text.

**What it does not check.** The checker looks at shape only. It never runs a
command and never decides whether a command is real or safe, whether a
Verification really ran, or whether an Undo would work. `RESULT: OK` means the
record is well formed. It does not mean the record is true. Rules 4 and 5 are
yours to keep.

A few things the checker accepts that you may want to avoid: any title at all,
any text in a field, and a runbook path that does not exist on disk.

## Wiring it in

Pick the lightest of these that works for you. All are optional.

### In `AGENTS.md`, `CLAUDE.md` or an equivalent instructions file

Add a short section to the file your assistant reads at the start of a session.
Paths below assume the default install folder; adjust them to your install.

```markdown
## Changing the setup (change-protocol)

- One change, one git commit. Stage your own files by name.
- Put a dated entry at the top of CHANGELOG.md in the same commit, with What,
  Why, Scope, Verification (only checks that ran) and Undo.
- If the change touches a system, add a rollback runbook in runbooks/: numbered
  steps, one command per step, no decisions. Prefer stop/disable to delete.
- Check the shape:
  `python3 -I -B ~/.local/share/change-protocol/tools/changeprotocol/chgcheck.py --kind changelog CHANGELOG.md`
- Never record a change that did not happen. Correct a mistake with a new entry.
```

For the `codex`, `opencode` and `generic` targets the installer writes a
snippet like this into a separate file for you to include. It never edits your
instruction files.

### As a Hermes skill

Install with `--target hermes`. The installer writes the skill to
`~/.hermes/skills/change-protocol/SKILL.md`, and the assistant then knows when
and how to follow the method. See [TARGETS.md](TARGETS.md) for what has been
run.

### As a Claude Code skill, or in Codex or OpenCode

`--target claude-code` writes the same skill for Claude Code; `codex` and
`opencode` write the instruction snippet. These follow each vendor's documented
conventions and are untested; [TARGETS.md](TARGETS.md) records what was and was
not verified.

### A git pre-commit hook (optional, never blocking)

This reports the shape of a staged `CHANGELOG.md` and of staged runbooks, and
never stops a commit. It checks the files as they are in your working folder,
not the staged copy. Save it as `.git/hooks/pre-commit` in your setup
repository and make it executable (`chmod +x .git/hooks/pre-commit`):

```sh
#!/bin/sh
# Advisory: report the shape of CHANGELOG.md and new or changed runbooks.
# Never blocks a commit.
CP_ROOT="${CP_ROOT:-$HOME/.local/share/change-protocol}"
CHK="$CP_ROOT/tools/changeprotocol/chgcheck.py"
if git diff --cached --name-only | grep -qx 'CHANGELOG.md'; then
  python3 -I -B "$CHK" --kind changelog CHANGELOG.md || true
fi
git diff --cached --name-only --diff-filter=AM -- 'runbooks/*.md' |
while IFS= read -r f; do
  python3 -I -B "$CHK" --kind runbook "$f" || true
done
exit 0
```

In a throwaway repository, a valid changelog and two valid runbooks printed
`PASS` and `RESULT: OK` for each, and a changelog with its entries in the wrong
order printed a `FAIL ...: C1:` line and `RESULT: INVALID`; in both cases the
commit still went through. If you would rather have the hook stop the commit,
remove the `|| true` and the final `exit 0` yourself; that is your decision,
and the checker's shape rules are not a judgement of the change.

## What not to do

- **Do not record what did not happen.** An unrun check written from
  expectation is worse than no check: it is evidence of something false.
- **Do not edit an old entry to fix it.** Add a new one.
- **Do not write steps that need a decision,** and do not chain commands with
  `&&` to squeeze two into one.
- **Do not delete where you can disable or move aside.**
- **Do not put secrets in records.** Entries and runbooks are read and shared.
- **Do not commit what is not yours.** Stage by name.
- **Do not skip the records for "small" changes.** Small changes are the ones
  nobody remembers.
- **Do not read `RESULT: OK` as approval.** It is a spell-check for structure.
