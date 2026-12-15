# Grounds

**Abstract.** This page lists the sources behind every statement that the other documents make about Hermes or about the open Agent Skills standard: word-for-word quotes from the official pages with their address and access date, the exact `--help` and `--version` text of the Hermes commands the documents name, the facts that come from one setup and cannot be checked from outside, and a table that says, rule by rule, whether each checker rule rests on an official page, on a convention or on an observation. A source proves what it says on the day it was read. It does not prove that the statement holds on your install.

As of 2026-12-14. Hermes v0.22.6 is the version whose help text was printed here.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## How to read this page

- **Accessed** is the date the page was read: 2026-12-14 for every row.
- **Quote** is text that exists on the page, copied word for word with the page's markup removed. Where the page's text broke across lines, the quote is joined into one line. No quote was shortened inside a sentence, and no two pieces were joined.
- The pages named here were read in a browser and saved as plain text, and each quote was then found in that saved text by a script. A first fetch of the Hermes skills page returned only its first part, so the rest was read from the browser copy.
- Tags in the other documents point here: `[docs: ID]` to a row of the first table, `[help: ID]` to a row of the second, `[observed]` to the third table, and `[convention]` for a choice made by this page or by one setup, for which no official page is cited.
- To check a quote yourself, open the page and use the browser's find on the first words of the quote. If markup splits the quote, search its first words, then its last words.
- A documentation page can describe a build newer or older than yours. Check your own version before you trust a page, this one included.
- This page names no absence of anything in the documentation. The pages listed below were read; the whole documentation set was not searched, so nothing here says that a feature, a rule or a command does not exist. The one statement of that shape is read from help text and is labelled as such (row HLP2).

## Official documentation quotes

Four pages were read in full. The first two belong to Hermes; the other two belong to the open Agent Skills standard that the Hermes skills page says it is compatible with.

- Hermes skills page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>
- Hermes creating-skills page: <https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills>
- Open standard, specification page: <https://agentskills.io/specification>
- Open standard, guidance page for skill creators: <https://agentskills.io/skill-creation/best-practices>

| ID | Used for | Source | Accessed | Quote (word for word, from the official page) |
|----|----------|--------|----------|-----------------------------------------------|
| DOC1 | ADOPTION: what skills are; the standard they follow | Hermes skills page, opening paragraph | 2026-12-14 | "Skills are on-demand knowledge documents the agent can load when needed. They follow a progressive disclosure pattern to minimize token usage and are compatible with the agentskills.io open standard." |
| DOC2 | ADOPTION: where skills live | Hermes skills page, second paragraph | 2026-12-14 | "All skills live in ~/.hermes/skills/ — the primary directory and source of truth." |
| DOC3 | PRACTICES habit 3: an agent can edit any skill | Hermes skills page, second paragraph | 2026-12-14 | "The agent can modify or delete any skill." |
| DOC4 | ADOPTION, CHECKER SK4: precedence across directories and the shadowed copy | Hermes skills page, section "Duplicate skill names" | 2026-12-14 | "Across directories, the higher-precedence directory wins (project → local → skills.create_dir → external_dirs), including for the same relative path (productivity/xdup local and external loads the local copy). The shadowed copy is hidden and a warning is logged." |
| DOC5 | ADOPTION, PRACTICES habit 1, CHECKER SK4: same-named skills in one directory | Hermes skills page, section "Duplicate skill names" | 2026-12-14 | "Inside one directory, two different skills that share a name are never guessed between. Both are listed under their exact relative path (for example a/one and b/two), and loading the bare name fails with Ambiguous skill name dup-demo: use one of a/one, b/two." |
| DOC6 | CHECKER SK4: identical copies | Hermes skills page, section "Duplicate skill names" | 2026-12-14 | "Identical copies of one skill (a symlink view or byte-identical copy) resolve to the shallowest path." |
| DOC7 | ADOPTION, CHECKER: when the stock advisory linter runs | Hermes skills page, section "What a skill entry looks like" | 2026-12-14 | "skill_manage runs an advisory linter on create, on SKILL.md patches, and on references/ writes and returns its findings in the tool result." |
| DOC8 | ADOPTION, CHECKER: the three rules of the stock linter and that it never blocks | Hermes skills page, section "What a skill entry looks like" | 2026-12-14 | "Three rules exist specifically for this shape: incident-log-shape (a body dense in PR/issue numbers), references-sprawl (more than 60 reference files), and oversized-body (a SKILL.md body past ~24k chars — skill_view loads the whole file and it stays in context for the rest of the session). They warn; they never block a write." |
| DOC9 | PRACTICES habit 3: the background review | Hermes skills page, section "Gating agent skill writes" | 2026-12-14 | "By default the agent writes skills freely — including from the background self-improvement review that runs after a turn." |
| DOC10 | PRACTICES habit 3, habit 5: the review can stage changes; approval gate | Hermes skills page, section "Agent-Managed Skills" | 2026-12-14 | "The background review can suggest or stage skill changes after a session, but the write-approval gate below lets you require human review before those changes land." |
| DOC11 | ADOPTION, PRACTICES habits 3 and 5: write approval | Hermes skills page, section "Gating agent skill writes" | 2026-12-14 | "If you'd rather approve every skill write first (small models that misjudge what they learned, secure environments, or just wanting eyes on the self-improvement loop), turn on the write-approval gate:" |
| DOC12 | PRACTICES habit 3 and 5: what write approval stages | Hermes skills page, section "Gating agent skill writes" | 2026-12-14 | "When write_approval: true, every skill_manage write (create / edit / patch / delete / write_file / remove_file) is staged instead of committed" |
| DOC13 | PRACTICES habit 3 and 5: what write approval does not cover | Hermes skills page, section "Gating agent skill writes" | 2026-12-14 | "It doesn't cover direct edits of skill files by the generic file tools or the terminal." |
| DOC14 | PRACTICES habit 2: a condition on toolsets | Hermes creating-skills page, section "Conditional Skill Activation", table row `requires_toolsets` | 2026-12-14 | "Skill is hidden when ANY listed toolset is not available" |
| DOC15 | PRACTICES habit 2: a condition on tools | Hermes creating-skills page, section "Conditional Skill Activation", table row `requires_tools` | 2026-12-14 | "Skill is hidden when ANY listed tool is not available" |
| DOC16 | PRACTICES habit 2: a condition on operating systems (the field named `platforms`) | Hermes skills page, section "Platform-Specific Skills" | 2026-12-14 | "Skills can restrict themselves to specific operating systems using the platforms field:" |
| DOC17 | ADOPTION, CHECKER SK2: name length and characters | Open standard, specification page, frontmatter table, row `name` | 2026-12-14 | "Max 64 characters. Lowercase letters, numbers, and hyphens only. Must not start or end with a hyphen." |
| DOC18 | CHECKER SK2: no doubled hyphen | Open standard, specification page, section "`name` field" | 2026-12-14 | "Must not contain consecutive hyphens (--)" |
| DOC19 | CHECKER SK3: name equals the folder | Open standard, specification page, section "`name` field" | 2026-12-14 | "Must match the parent directory name" |
| DOC20 | ADOPTION, CHECKER SK5: description ceiling | Open standard, specification page, frontmatter table, row `description` | 2026-12-14 | "Max 1024 characters. Non-empty. Describes what the skill does and when to use it." |
| DOC21 | ADOPTION, CHECKER SK8: body-length guidance | Open standard, specification page, section "Progressive disclosure" | 2026-12-14 | "Keep your main SKILL.md under 500 lines. Move detailed reference material to separate files." |
| DOC22 | ADOPTION, CHECKER SK8: the same guidance on the standard's second page | Open standard, guidance page for skill creators, section "Structure large skills with progressive disclosure" | 2026-12-14 | "The specification recommends keeping SKILL.md under 500 lines and 5,000 tokens" |
| DOC23 | ADOPTION: the standard's reference validator is named | Open standard, specification page, section "Validation" | 2026-12-14 | "Use the skills-ref reference library to validate your skills:" |
| DOC24 | ADOPTION: what that validator is said to check | Open standard, specification page, section "Validation" | 2026-12-14 | "This checks that your SKILL.md frontmatter is valid and follows all naming conventions." |
| DOC25 | ADOPTION, CHECKER SK5: a 60-character description appears in a Hermes page's own wording | Hermes skills page, section "Learning a skill from sources" | 2026-12-14 | "authors a skill that follows the house authoring standards (≤60-char description, the standard section order, Hermes-tool framing, no invented commands)" |
| DOC26 | CHECKER SK9: the format example has a "When to Use" section | Hermes creating-skills page, section "SKILL.md Format" (the example's "When to Use" heading, then this line) | 2026-12-14 | "Trigger conditions — when should the agent load this skill?" |
| DOC27 | PRACTICES habit 4: the docs tell you to run a skill and check | Hermes creating-skills page, section "Test It" | 2026-12-14 | "Run the skill and verify the agent follows the instructions correctly:" |
| DOC28 | PRACTICES habit 1: the list of skills is part of the system prompt | Hermes skills page, section "Skills added during a conversation" | 2026-12-14 | "The list of skills the agent picks from is part of the conversation's system prompt, which stays fixed so the provider's prompt cache keeps working." |
| DOC29 | CHECKER SK1: frontmatter is required | Open standard, specification page, section "SKILL.md format" | 2026-12-14 | "The SKILL.md file must contain YAML frontmatter followed by Markdown content." |
| DOC30 | CHECKER SK1: `name` is required | Open standard, specification page, section "`name` field" | 2026-12-14 | "The required name field:" |
| DOC31 | CHECKER SK1: `description` is required | Open standard, specification page, section "`description` field" | 2026-12-14 | "The required description field:" |
| DOC32 | CHECKER: what a skill is | Open standard, specification page, section "Directory structure" | 2026-12-14 | "A skill is a directory containing, at minimum, a SKILL.md file:" |
| DOC33 | CHECKER SK2: the standard's wording on characters (a known difference with the checker) | Open standard, specification page, section "`name` field" | 2026-12-14 | "May only contain unicode lowercase alphanumeric characters (a-z, 0-9) and hyphens (-)" |
| DOC34 | CHECKER SK6, SK7: the folder names the Hermes page lists for support files | Hermes skills page, section "Skill Directory Structure" | 2026-12-14 | "Third-party URL and GitHub installs include SKILL.md plus the exact local files it references under references/, templates/, scripts/, assets/, and examples/." |
| DOC35 | PRACTICES habit 5: a skill is a document the agent follows | Hermes skills page, section "Project-Local Skills", subsection "Trusting a project" | 2026-12-14 | "Skills are procedure documents the agent follows" |
| DOC36 | ADOPTION, PRACTICES habit 4: the standard's guidance on running a skill against real tasks | Open standard, guidance page for skill creators, section "Refine with real execution" | 2026-12-14 | "Run the skill against real tasks, then feed the results — all of them, not just failures — back into the creation process." |
| DOC37 | PRACTICES habit 2: the standard's guidance on how wide a skill should be | Open standard, guidance page for skill creators, section "Design coherent units" | 2026-12-14 | "Skills scoped too narrowly force multiple skills to load for a single task, risking overhead and conflicting instructions. Skills scoped too broadly become hard to activate precisely." |
| DOC38 | ADOPTION: the standard's pointer to a guide on testing skills | Open standard, guidance page for skill creators, section "Next steps" | 2026-12-14 | "Evaluating skill output quality — Set up test cases, grade results, and iterate systematically." |

## Hermes help text

Each block is the text printed by the command named, on Hermes v0.22.6, on 2026-12-14, with the output not attached to a terminal (lines wrap at 80 columns; a wider terminal wraps them elsewhere). Only `--help` and `--version` were run. No command that lists, creates, changes or deletes anything was run.

### HLP1: `hermes --version`

First line as printed. The following lines hold local paths and are left out. The build string carries a suffix after the version number (`+1.g2323c4b.dirty`); this page calls the install v0.22.6 and does not interpret the suffix.

```
Hermes Agent v0.22.6+1.g2323c4b.dirty (2026.9.24) · stable · local 2323c4b86e2e
```

### HLP2: `hermes skills --help`

```
usage: hermes skills [-h]
                     {trust,untrust,browse,search,install,inspect,list,check,update,audit,uninstall,reset,list-modified,diff,opt-out,opt-in,repair-official,publish,snapshot,tap,config} ...

Search, install, inspect, audit, configure, and manage skills from skills.sh,
well-known agent skill endpoints, GitHub, ClawHub, and other registries.

positional arguments:
  {trust,untrust,browse,search,install,inspect,list,check,update,audit,uninstall,reset,list-modified,diff,opt-out,opt-in,repair-official,publish,snapshot,tap,config}
    trust               Trust a project so its repo-local skills
                        (./.hermes/skills, ./.agents/skills) load
    untrust             Revoke project-skill trust for a repo
    browse              Browse all available skills (paginated)
    search              Search skill registries
    install             Install a skill
    inspect             Preview a skill without installing
    list                List installed skills
    check               Check installed hub skills for updates
    update              Update installed hub skills
    audit               Re-scan installed hub skills
    uninstall           Remove a hub-installed skill
    reset               Reset a bundled skill — clears 'user-modified'
                        tracking so updates work again
    list-modified       List bundled skills you've edited (which `hermes
                        update` keeps)
    diff                Show how your copy of a bundled skill differs from the
                        stock version
    opt-out             Stop bundled skills from being seeded into this
                        profile
    opt-in              Re-enable bundled-skill seeding (undo opt-out)
    repair-official     Backfill or restore official optional skills from repo
                        source
    publish             Publish a skill to a registry
    snapshot            Export/import skill configurations
    tap                 Manage skill sources
    config              Interactive skill configuration — enable/disable
                        individual skills

options:
  -h, --help            show this help message and exit
```

Facts read from this block, and nothing wider:

- The subcommands the block lists are `trust`, `untrust`, `browse`, `search`, `install`, `inspect`, `list`, `check`, `update`, `audit`, `uninstall`, `reset`, `list-modified`, `diff`, `opt-out`, `opt-in`, `repair-official`, `publish`, `snapshot`, `tap` and `config`: twenty-one in all. None is named validate or lint. This is a statement about this help text on this version. It is not a statement about the rest of the Hermes documentation or about any other version.
- The block describes `check` as "Check installed hub skills for updates", `audit` as "Re-scan installed hub skills" and `config` as "Interactive skill configuration — enable/disable individual skills". The first two act on skills installed from a registry; neither is a shape check on a folder of your own skills.

## Facts from one setup (observed)

These rows are the maintainer's account of one setup. No log, file or transcript from that setup is published, so none of them can be checked from outside. Each is one observation, not a rule, and this page offers no evidence that acting on any of them helps.

| ID | What one setup observed | Used for |
|----|-------------------------|----------|
| OBS1 | A copy of a stock skill was once saved under the same bare name in a category folder. Loading the bare name then failed with an "Ambiguous skill name" message. The breakage was noticed days later, when the system prompt's list of skills showed the name twice. | PRACTICES habit 1 |
| OBS2 | One skill held a part that was wrong outside one context (one provider, one role). The setup split it into a core skill and a narrower one, because it did not use any condition for a model or a provider. It did the cut with a backup and a one-line undo written down first, and checked afterwards that no line had vanished. | PRACTICES habit 2 |
| OBS3 | A background review edited a skill minutes after a session ended, so a patch written from an earlier read of the file missed text. | PRACTICES habit 3 |
| OBS4 | A new skill was checked by listing the skills, loading the new one by its bare name and making one live call per branch of its logic, with the model told to touch no files and run no commands. The setup wrote down the paths it had not tested. | PRACTICES habit 4 |
| OBS5 | For a skill that another agent or a person would rely on, the whole draft was shown to a person first, with the open decisions and a proposed default for each. The draft was kept outside the active skills folder, marked as a draft, until it was approved. | PRACTICES habit 5 |
| OBS6 | Skills archived inside the skills folder stayed discoverable. The setup moved its archives outside the tree. | PRACTICES, other cautions |
| OBS7 | A `write_file` call on an existing support file replaced the whole file. The setup patched instead. | PRACTICES, other cautions |
| OBS8 | The checker's outputs shown in CHECKER.md and PRACTICES.md are real: they were printed by `skillcheck.py` at the commit that holds this page, run on the committed fixtures under `tests/fixtures/` and on small invented folders in a scratch area. To reproduce a fixture output, run the command shown against the same fixture; the invented folders are described in the text beside each output. | CHECKER, PRACTICES |

One difference between an observation and a page is stated openly. The Hermes page says that two different skills sharing a name in one directory are both listed under their exact relative paths [docs: DOC5]. Row OBS1 comes from a setup whose account was that the listing tool alone did not show the problem. This page did not reproduce either account and cannot say whether the cause is a version, a different listing surface or something else.

## Grounding of each rule

Each checker rule rests on an official page, on a convention, or on both. **Official** means the figure or the behaviour is on a page quoted above. **Convention** means this page or one setup chose it, and no official page requires it. **Observed** means the one-setup account in the table above.

| Rule | What the checker looks for | Grounding | Rows |
|------|----------------------------|-----------|------|
| SK1 | Frontmatter present, closed and readable; a `name`; a `description`; a body that is not empty | Official for frontmatter, `name` and `description`; convention for the non-empty body and for the exact parser, which reads a subset of YAML | DOC29, DOC30, DOC31 |
| SK2 | `name` is at most 64 characters, of lowercase letters, digits and single hyphens, with no hyphen at either end | Official, with one known narrowing: the checker accepts only the ASCII letters a to z, where the standard's wording is "unicode lowercase alphanumeric characters (a-z, 0-9)" | DOC17, DOC18, DOC33 |
| SK3 | `name` equals the name of the folder that holds `SKILL.md` | Official | DOC19 |
| SK4 | No two skills under one root share a `name` | Official for what Hermes does with same-named skills in one directory; observed for the account of one setup. The checker also flags byte-identical copies, which the docs say resolve to one path, so that part is the checker's own choice | DOC5, DOC6, DOC4, OBS1 |
| SK5 | `description` is at most 1024 characters; with flags, a lower ceiling and a required start | Official for 1024. Convention for a lower ceiling and for a required start such as "Use when". A Hermes page names a 60-character description as part of the standards its `/learn` feature follows, which shows the figure exists in Hermes's own wording; none of the four pages read requires it of every skill | DOC20, DOC25 |
| SK6 | Every support file the body names exists | Convention. The folder names come from the pages' directory trees; Hermes lists one more folder, `examples/`, which the checker does not read | DOC32, DOC34 |
| SK7 | A support folder holds files but its name is not in the body | Convention | DOC34 |
| SK8 | The body is longer than 500 lines; with flags, outside a word range | Official for the 500-line guidance. Convention for the word range. The stock linter's separate size check, in characters, is not repeated | DOC21, DOC22, DOC8 |
| SK9 | With a flag, a heading "When to Use" in the body | Convention. The format example on the Hermes creating-skills page carries a "When to Use" section, and a Hermes page speaks of "the standard section order"; neither page says every skill must have it | DOC26, DOC25 |
| SP1 | In split mode, no non-blank line of the original is missing from the parts | Convention (this page's own method). It proves only that no line vanished | none |

The rules the checker leaves to the stock linter are quoted in rows DOC7 and DOC8: bodies shaped like incident logs, more than 60 reference files, and a body past about 24,000 characters.
