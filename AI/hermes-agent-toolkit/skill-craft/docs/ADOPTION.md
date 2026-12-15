# Should you adopt this? Maybe not

**Abstract.** This page helps you decide whether to use the skill-craft page: a few documents and one small read-only script that reports shape problems in a folder of skills for Hermes. It puts what the official guidance already gives you first, and says plainly that this page adds little to it. It then lists who might want the rest, who should not, the alternatives, the costs and a read-only decision table. No measurement shows that any of it helps, and the page says so again where it matters.

This page is a proposal, not a definitive way to manage skills. No measurement shows that these habits improve a skill library.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing on this page asks you to install, create, change or delete anything. If you read it and decide against adopting, that is a good outcome, not a failure.

Words used here. A **skill** is a folder that holds a file named `SKILL.md` [docs: DOC32]. The **frontmatter** is the block of settings at the top of that file, between two lines of three dashes. The **stock linter** is the advisory check that Hermes runs when an agent writes a skill [docs: DOC7]. The **checker** is the one script of this page, `skillcheck.py`. An **adopter** is any person or agent deciding whether to use this page. The **operator** is the person who owns the skills folder and decides.

## How to use this page (steps for an agent)

1. Read sections 1 to 6.
2. Run only the rows of the decision table at the end that you need. Each row reads and changes nothing. If you are unsure that a command only reads, do not run it; ask the operator.
3. Write down the answer to each row. An unknown answer counts as "toward no", and you say so.
4. Apply the rule and the override rule that follow the table.
5. Report to the operator: the outcome first, then one line per row, then what is unknown.
6. Do not install anything, edit any skill, or change any setting on the strength of this page. The operator decides what happens next.

## 1. What the official guidance already gives you

Read these first. Every figure below is quoted from the page that states it, on the access date 2026-12-14; the full rows are in [GROUNDS.md](GROUNDS.md).

- **What a skill is, and the standard behind it.** Hermes says: "Skills are on-demand knowledge documents the agent can load when needed." The next sentence of that page says that skills are compatible with the agentskills.io open standard [docs: DOC1]. The standard's specification page says: "A skill is a directory containing, at minimum, a SKILL.md file:" [docs: DOC32].
- **The name.** The specification page, in its table of frontmatter fields, says: "Max 64 characters. Lowercase letters, numbers, and hyphens only. Must not start or end with a hyphen." [docs: DOC17] It adds "Must not contain consecutive hyphens (--)" [docs: DOC18] and "Must match the parent directory name" [docs: DOC19].
- **The description.** "Max 1024 characters. Non-empty. Describes what the skill does and when to use it." [docs: DOC20]
- **The length of the body.** "Keep your main SKILL.md under 500 lines. Move detailed reference material to separate files." [docs: DOC21] The standard's second page repeats the figure and adds a token figure: "The specification recommends keeping SKILL.md under 500 lines and 5,000 tokens" [docs: DOC22].
- **Two skills with one name.** Hermes says: "Inside one directory, two different skills that share a name are never guessed between. Both are listed under their exact relative path (for example a/one and b/two), and loading the bare name fails with Ambiguous skill name dup-demo: use one of a/one, b/two." [docs: DOC5] For skills in different directories: "The shadowed copy is hidden and a warning is logged." [docs: DOC4]
- **A check that already runs.** "skill_manage runs an advisory linter on create, on SKILL.md patches, and on references/ writes and returns its findings in the tool result." [docs: DOC7] It has three named rules: `incident-log-shape`, `references-sprawl` and `oversized-body`, and "They warn; they never block a write." [docs: DOC8]
- **A gate on writes.** Hermes describes a write-approval setting [docs: DOC11]. With it on, "every skill_manage write (create / edit / patch / delete / write_file / remove_file) is staged instead of committed" [docs: DOC12]. The docs also say what the gate does not cover: "It doesn't cover direct edits of skill files by the generic file tools or the terminal." [docs: DOC13]
- **Testing a skill.** The Hermes creating-skills page says: "Run the skill and verify the agent follows the instructions correctly:" [docs: DOC27] The standard's guidance page says: "Run the skill against real tasks, then feed the results — all of them, not just failures — back into the creation process." [docs: DOC36] It also points to a guide: "Evaluating skill output quality — Set up test cases, grade results, and iterate systematically." [docs: DOC38]
- **Hermes's own wording on authored skills.** A Hermes page says that the `/learn` feature authors a skill that follows "the house authoring standards (≤60-char description, the standard section order, Hermes-tool framing, no invented commands)" [docs: DOC25].
- **A reference validator for the open standard.** The specification page says: "Use the skills-ref reference library to validate your skills:" [docs: DOC23] and "This checks that your SKILL.md frontmatter is valid and follows all naming conventions." [docs: DOC24] This page did not install or run that library and says nothing about how it compares with the checker.

**This page adds little to that.** It adds two things only: a small script that reads a whole folder of skills at any time and prints what does not match a few shape rules, and five small habits taken from one setup, written in [PRACTICES.md](PRACTICES.md). Neither is measured, and neither is the only way to reach the same ends.

## 2. What this page is

- A set of documents, and one read-only script, `tools/skill-craft/skillcheck.py`, that you copy and run. It needs Python 3.10 or newer and nothing else. [CHECKER.md](CHECKER.md) states every rule exactly.
- The script reads a folder; it never edits, fixes, installs or runs anything it finds, and it does not use the network.
- It is not a Hermes feature, not an official tool, and not affiliated with the Hermes project or the open standard.
- It does not judge whether a skill is good. It judges only shape: whether the frontmatter reads, whether names and folders match, whether a named support file exists, and a few conventions you can switch on.
- The stock linter runs when an agent writes a skill [docs: DOC7]. The checker runs over a whole folder at any time you choose, including skills written by hand. They look at different things. The checker leaves three rules to the stock linter and does not repeat them: bodies shaped like incident logs, more than 60 reference files, and a body past about 24,000 characters [docs: DOC8]. The checker is not offered as a replacement for the stock linter or for any official validator, and this page did not compare them on a real library.

## 3. Who might want this

Each reason is one that a person might hold. None is shown to hold in general, and each has an alternative.

- **A library that has grown to many skills.** A script reads a long folder faster than a person does (not measured here). That is a statement about reading time, not about the quality of the library. Alternative: read the folder yourself, or do nothing.
- **Several authors.** Different people may name and arrange skills in different ways, and a script applies the same few rules to all of them. Alternative: agree the rules in writing and rely on review.
- **Skills written by agents.** By default the agent writes skills freely, including from a background review that runs after a turn [docs: DOC9], and the stock linter warns but never blocks [docs: DOC8]. A later read of the whole folder is one option for looking at what has accumulated. Alternative: turn on the write-approval gate [docs: DOC11].

## 4. Who should not

- **A small library.** If you can read the whole list in one sitting, a script has little to show you. Alternative: do nothing.
- **A single author who knows every skill.** The cost of a script may then be larger than what it reports. Alternative: do nothing.
- **Anyone satisfied with the stock linter.** If its warnings at write time are enough for you [docs: DOC7], this page has no reason to be on your machine.
- **Anyone who wants a judgement of quality.** The checker reads shape, never meaning.
- **Anyone who does not want one more script to keep.** See the costs below.

## 5. Alternatives

Each is cheaper to start with than this page.

- **Do nothing.** Hermes already reports a name clash when loading by bare name [docs: DOC5], and the stock linter already warns on three shapes when an agent writes [docs: DOC8].
- **Rely on the stock linter.** It needs no setup of yours [docs: DOC7].
- **Use the open standard's reference validator.** It is named on the specification page [docs: DOC23]. This page did not run it.
- **Turn on write approval.** Every `skill_manage` write is staged instead of committed [docs: DOC12]. The docs say the gate does not cover direct edits by file tools or the terminal [docs: DOC13].
- **Read the folder with a plain file listing of your own.** For example `find <folder> -name SKILL.md`, which is an ordinary system command and not a Hermes command [convention].

## 6. Costs

- **A script to keep.** One file, copied by you, which you must update yourself if your needs or the pages change.
- **Rules to tune.** The numeric limits default to the official figures quoted above. Two rules that are on by default, SK6 and SK7, are conventions of this page. Every stricter setting is a convention of this page or of one setup and is off until you switch it on ([CHECKER.md](CHECKER.md)).
- **False positives.** The checker reads a subset of YAML and uses simple text matching. [CHECKER.md](CHECKER.md) lists the cases found so far. A finding is a prompt to look, never a verdict.
- **Attention.** Output has to be read by a person.
- **Drift.** The figures here come from pages read on 2026-12-14, while Hermes v0.22.6 was installed. A page can describe a build newer or older than yours [convention].

## 7. A minimal first step

Nothing here touches your Hermes install or your real skills folder.

1. Make a copy of your skills folder somewhere else, with your own file tools. Work only on the copy.
2. Copy `tools/skill-craft/skillcheck.py` into the same place and run it on the copy with every default:

```
python3 -I -B skillcheck.py <your copy of the skills folder>
```

3. Read what it prints, one line per finding. Stop there. Nothing has to be fixed because the checker printed it, and the checker fixes nothing.

A folder with no findings prints nothing on standard output and prints one line of counts on standard error. This is the real output of the checker on the invented folder `tests/fixtures/clean` of this page, run from the page's own folder:

```
python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/clean
skillcheck: 2 skills, 0 errors, 0 warnings
```

A folder with a finding prints one line for it. This is the real output on the invented folder `tests/fixtures/SK3`, where a skill's name differs from its folder:

```
python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK3
tests/fixtures/SK3/demo-skill/SKILL.md:2: SK3: name 'other-skill' differs from its folder 'demo-skill'
skillcheck: 1 skills, 1 errors, 0 warnings
```

The first line is on standard output; the line that begins `skillcheck:` is on standard error. The exit code is 1 here, because a finding of kind error is present.

## 8. Honest limits

- **No measurement.** Nothing here shows that the checker or any habit helps. The five habits come from one setup, and the account of it cannot be checked from outside.
- **Conventions are not rules.** Everything beyond the quoted figures is a choice of this page or of one setup, and you may change or skip it.
- **The checker has false positives and false negatives.** It cannot judge quality or meaning.
- **One platform tested.** Hermes v0.22.6 only; the checker itself was run with Python on Linux.
- **Dates.** Pages were read on 2026-12-14. A page read later may say something else.

## Decision table

These rows read and change nothing. Run only the ones you need. The page shows no Hermes command that lists, creates, changes or deletes anything.

| Row | Question | Read-only command | How to read the answer |
|-----|----------|-------------------|------------------------|
| 1 | Which Hermes version is installed? | `hermes --version` [help: HLP1] | Note it. This page read v0.22.6. A version far from that one means more to check before you trust any figure here. |
| 2 | What does the skills command offer on your version? | `hermes skills --help` [help: HLP2] | On v0.22.6 the printed list has no action named validate or lint (a statement about that help text only). If your list has one, read its help text first. Neither answer decides anything alone. |
| 3 | How many skills does the folder hold? | `find <folder> -name SKILL.md` [convention] | One line per skill. A list short enough to read at once points toward no. A long list points toward yes. |
| 4 | What does the checker say with every default, on a copy of your folder? | `python3 -I -B skillcheck.py <your copy of the folder>` [convention] | No findings: toward no. Findings you agree with: toward yes. Findings you do not agree with: look at the false-positive list in [CHECKER.md](CHECKER.md) before you decide. |

**The rule.** Count the rows that point toward no. If row 3 is short and row 4 prints nothing, do not adopt. In every other case, take the minimal first step in section 7 and no more until the operator says otherwise.

**The override.** The operator's decision outranks every row, in either direction. An agent that runs this table reports its answers and waits; it adopts nothing because of a row.
