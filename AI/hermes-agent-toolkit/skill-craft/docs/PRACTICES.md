# Five small habits from one setup

**Abstract.** This page describes five small habits for keeping a folder of Hermes skills tidy: check names across a whole folder, split a skill and prove no line was lost, read a skill again right before changing it, check a new skill by using it, and show the full draft to a person before installing it. Each habit comes from one setup, each is offered as an option with its alternative, and for each one the answer to "does it help?" is the same: there is no evidence that it does. Skip any of them, change any of them, or use none.

This page is a proposal, not a definitive way to manage skills. No measurement shows that these habits improve a skill library.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Words used here. A **skill** is a folder that holds a file named `SKILL.md` [docs: DOC32]. A **bare name** is the skill's `name` without any folder in front of it. The **system prompt** is the text the agent receives at the start of every conversation; Hermes says the list of skills is part of it [docs: DOC28]. The **checker** is `skillcheck.py` of this page ([CHECKER.md](CHECKER.md)). The **operator** is the person who owns the skills.

## How to read this page

- The five habits are independent. Each has a label line in the same form: *one setup's habit, no evidence it helps, alternative: X*.
- "One setup" means the maintainer's own. The accounts behind the habits are listed in [GROUNDS.md](GROUNDS.md) (rows OBS1 to OBS7). No log or transcript is published, so a reader cannot check them [observed].
- A habit is not a rule and not a recommendation. Where a figure is official, the page quotes the official page.
- The page shows no Hermes command that lists, creates, changes or deletes anything. Where a habit needs such a step, it names the step in plain words and leaves the command to your own documentation.

## Habit 1. Check names across a whole folder

*One setup's habit, no evidence it helps, alternative: rely on the listing tool and on the loader's own error.*

**What the setup does.** It lists the skills folder on disk and checks the names there, not only through the listing tool. After copying any skill, it loads the copy by its bare name.

**Why a person might want it.** In one setup, a copy of a stock skill was once saved under the same bare name in a category folder. Loading the bare name then failed with an "Ambiguous skill name" message. The breakage was noticed only days later, when the system prompt's list of skills showed the name twice [observed]. Hermes describes that failure: "Inside one directory, two different skills that share a name are never guessed between. Both are listed under their exact relative path (for example a/one and b/two), and loading the bare name fails with Ambiguous skill name dup-demo: use one of a/one, b/two." [docs: DOC5]

The setup's account was that the listing tool alone did not show the problem. The docs say both skills are listed under their exact relative paths. The two accounts differ, and this page did not reproduce either one, so it cannot say why [observed].

**The alternative.** Rely on the listing tool and on the loader's own error, which names both paths [docs: DOC5]. For skills in different directories there is no error at all: "The shadowed copy is hidden and a warning is logged." [docs: DOC4]

**How to try it.** The checker's rule SK4 does the folder-wide check: no two skills under one folder may share a `name`, nested folders included. This is the real output on the invented folder `tests/fixtures/SK4`, where a skill and a skill in a nested folder share a name:

```
python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK4
tests/fixtures/SK4/demo-skill/SKILL.md:2: SK4: name 'demo-skill' is used by 2 skills: tests/fixtures/SK4/demo-skill/SKILL.md, tests/fixtures/SK4/extras/demo-skill/SKILL.md
skillcheck: 2 skills, 1 errors, 0 warnings
```

SK4 cannot say which copy you meant to keep. That choice is yours. Two more limits: it also reports byte-identical copies, which Hermes says resolve to the shallowest path [docs: DOC6], and it compares only the skills under the one folder you give it, so a name used in two different skills directories is not seen.

**No evidence it helps.** One account of one setup is all there is.

## Habit 2. Split a skill and prove no line was lost

*One setup's habit, no evidence it helps, alternative: keep one skill and accept the extra text.*

**What the setup does.** When one skill held a part that was wrong outside one context (one provider, one role), the setup split it into a core skill and a narrower one. It did so because it did not use any condition for a model or a provider [observed]. This page says nothing about whether such a condition exists. The conditions that the docs list are on toolsets ("Skill is hidden when ANY listed toolset is not available" [docs: DOC14]), on tools ("Skill is hidden when ANY listed tool is not available" [docs: DOC15]) and on operating systems, through a field named `platforms`: "Skills can restrict themselves to specific operating systems using the platforms field:" [docs: DOC16].

The steps the setup used:

1. Back up first, and write down a one-line undo (for example, "copy the backup folder back over the new one").
2. Cut by section, from the file as it is at that moment, not from an older copy.
3. Give each part its own frontmatter, a "When to Use" section and a sentence that says its scope. The docs' format example has a "When to Use" section, with the line "Trigger conditions — when should the agent load this skill?" under it [docs: DOC26].
4. Prove that no non-blank line of the original is missing from the union of the parts.

**Why a person might want it.** Step 4 is a mechanical question with a yes-or-no answer, which a person can ask in a second. The checker's split mode asks it: it removes the frontmatter of each file, ignores blank lines, folds runs of whitespace to one space, and looks for every original line in the parts. The fixtures hold a small original and two parts:

```
original.md           part-a.md        part-b.md        part-b-full.md
  # Big                 # Big            # Extra           # Extra
  alpha step            alpha step       gamma step        gamma step
  beta step             beta step                          delta step
  gamma   step
  delta step
```

(Each file also has its own frontmatter, which the check ignores.) This is the real output when the second part lacks the last line:

```
python3 -I -B tools/skill-craft/skillcheck.py --split tests/fixtures/split/original.md tests/fixtures/split/part-a.md tests/fixtures/split/part-b.md
tests/fixtures/split/original.md:11: SP1: line not found in any part: delta step
skillcheck: split: 5 lines checked, 1 lost
```

The exit code is 1. With the full second part the same command prints only the counts line `skillcheck: split: 5 lines checked, 0 lost` and exits 0. (The five lines counted are the five non-blank lines of the original after its frontmatter.)

**What the check does not prove.** It proves only that no line vanished. It does not prove that the split is a good idea, that the parts read well, or that anything still triggers correctly. A line that was moved, or changed by one character, is a lost line to the check, and a line the parts added is not judged at all.

**The alternative.** Keep one skill and accept the extra text. A skill carries its whole body into the agent's context when it is loaded [docs: DOC8], so the extra text has a cost; this page has not measured it. The open standard's guidance page names a cost on both sides of the choice: "Skills scoped too narrowly force multiple skills to load for a single task, risking overhead and conflicting instructions. Skills scoped too broadly become hard to activate precisely." [docs: DOC37]

**No evidence it helps.** The setup reports a split and a loss check. It reports no measurement of any result.

## Habit 3. Read a skill again right before patching it

*One setup's habit, no evidence it helps, alternative: turn on write approval.*

**What the setup does.** It reads the file again immediately before writing to it. When the same paragraph must live in several skills, it keeps one source copy and compares the others against it with a diff tool.

**Why a person might want it.** The docs say an agent can modify or delete any skill [docs: DOC3], and describe a background review that writes skills after a turn. The skills page says (quote): "By default the agent writes skills freely — including from the background self-improvement review that runs after a turn." [docs: DOC9] In one setup such a review edited a skill minutes after a session ended, so a patch written from an earlier read of the file missed text [observed].

**The alternative.** Turn on the write-approval gate that the docs describe [docs: DOC11]. With it on, "every skill_manage write (create / edit / patch / delete / write_file / remove_file) is staged instead of committed" [docs: DOC12]. The docs also say what it leaves out: "It doesn't cover direct edits of skill files by the generic file tools or the terminal." [docs: DOC13] So the gate and the habit cover different paths. This page does not favour either, and does not know which one suits your setup.

**How to try it.** Before a patch, open the file again and compare it with the version your patch was written from. No command is shown here, because the tools differ.

**No evidence it helps.** One observed edit is not a rate, and no count of how often it happens is available.

## Habit 4. Check a new skill by using it

*One setup's habit, no evidence it helps, alternative: load it and trust it.*

**What the setup does.**

1. List the skills with whatever listing your setup provides, and confirm that the new skill is there and enabled. (The help text of the Hermes skills command lists an action for enabling and disabling individual skills: "Interactive skill configuration — enable/disable individual skills" [help: HLP2].)
2. Load the skill by its bare name.
3. Make one live call for each branch of the skill's logic, for example one thin request and one complete request, with the model told to touch no files and run no commands.
4. Write down the paths that were not tested, for example a messaging platform, a task-board card or a multi-turn gate, instead of implying coverage.

**Why a person might want it.** The docs already tell the author to run the skill and look: "Run the skill and verify the agent follows the instructions correctly:" [docs: DOC27]. The standard's guidance page says: "Run the skill against real tasks, then feed the results — all of them, not just failures — back into the creation process." [docs: DOC36] The habit adds two things to that: one call per branch, and a written list of what was not covered. A small record might look like this, for an invented skill:

```
Skill: example-notes (invented)
Branch                 Request used                    Result          Tested
thin request           "make notes"                    asks one thing  yes
complete request       "make notes on the file X"      writes notes    yes
messaging platform     -                               -               NOT tested
multi-turn gate        -                               -               NOT tested
```

**The alternative.** Load it and trust it.

**How to try it.** The page shows no command for this habit. The checker can still read the folder before you start (`python3 -I -B skillcheck.py <folder>`, as in [ADOPTION.md](ADOPTION.md)); it says nothing about whether the skill behaves.

**No evidence it helps.** A record of what was tried is a record, not a result.

## Habit 5. Show the full draft before installing

*One setup's habit, no evidence it helps, alternative: the docs' write-approval setting, or no gate.*

**What the setup does.** For a newly written or materially changed skill that another agent or a person will rely on, it shows the whole text to a person, lists the open decisions with a proposed default for each, and installs only after approval. While approval is pending, the draft stays in a place outside the active skills folder and is marked as a draft.

**Why a person might want it.** Hermes calls skills "procedure documents the agent follows" [docs: DOC35]. Seeing the whole text before it takes effect gives the operator a chance to say no. The same can be said of any review step, and nothing here shows that this one catches more than another.

**The alternative.** The write-approval setting stages writes made through the skill tool so that a person can approve or reject them [docs: DOC11, DOC12]; it does not cover direct edits by file tools or the terminal [docs: DOC13]. The other alternative is no gate at all. This page does not favour any of the three.

**How to try it.** Keep the draft in a folder that is not one of the folders your setup reads for skills; check your own configuration for which those are [convention]. You may run the checker on the draft folder first (`python3 -I -B skillcheck.py <draft folder>`) so that the person reads a draft without shape findings. That step is optional.

**No evidence it helps.** One setup's practice, with no comparison.

## Other cautions, observed in one setup

Both are single observations. Neither is a rule, and no evidence is offered that acting on either helps.

- Archiving skills inside the skills folder kept them discoverable, so the setup moved its archives outside the tree [observed]. The checker skips folders named `.archive`, `.git` and `.hub`; that is a choice of the checker and says nothing about what Hermes reads [convention].
- A `write_file` call on an existing support file replaced the whole file, so the setup patched instead [observed]. This page did not test the behaviour again.

## What this page leaves out

It gives no procedure for merging skills and no opinion on how many skills a library should have. It makes no claim about any model or provider.
