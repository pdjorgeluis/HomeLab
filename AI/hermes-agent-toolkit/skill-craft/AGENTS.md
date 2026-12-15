# AGENTS.md — working on skill-craft

Instructions for AI agents and people who change this repository. (To *decide
whether to use the page*, see `docs/ADOPTION.md`. For the five habits, see
`docs/PRACTICES.md`. For the checker, see `docs/CHECKER.md`.)

**Abstract.** This repo holds a short proposal for keeping a folder of Hermes
skills tidy: documents that point to the official guidance first and add five
small habits from one setup, and one read-only script, `skillcheck.py`, that
reports shape problems in a folder of skills. It is a proposal, not a definitive
way to manage skills, and no measurement shows that its habits improve a skill
library. Keep it that way: no dependencies, hermetic tests, no private data, no
persona, and a checker that checks shape and never judges. Run
`bash scripts/check.sh` before every commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `README.md` what the page is, what it is not, requirements.
- `docs/` guides: `ADOPTION.md` (official guidance first, fit, alternatives,
  the decision table), `PRACTICES.md` (five habits from one setup), `CHECKER.md`
  (flags, rules SK1 to SK9, split mode SP1, parser, exit codes), `GROUNDS.md`
  (every outside quote, every `--help` text, the account behind each habit),
  `PRIVACY.md`.
- `tools/skill-craft/skillcheck.py` the checker (one file).
- `scripts/check.sh` runs every check; `scripts/doccheck.py` the document and
  tag checks; `scripts/privacy-scan.py` the privacy gate.
- `tests/` hermetic tests; `tests/fixtures/` small invented skill folders, one
  per rule, a clean one and the split set.
- `NOTICE.md`, `LICENSE`, `CHANGELOG.md`.

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. A test builds its own tree or uses the committed fixtures; it must not
   depend on what else the repository holds. The one exemption is a terms file
   named by `SC_TERMS_FILE`.
4. **It is a proposal, and it says so.** Each of `README.md`,
   `docs/ADOPTION.md`, `docs/PRACTICES.md` and `docs/CHECKER.md` carries, on one
   line, the sentence "This page is a proposal, not a definitive way to manage
   skills. No measurement shows that these habits improve a skill library."
   Never write or hint that the method is better, an improvement or the way to
   do it, unless a measurement is published here. Phrase every method as an
   option with its alternative. Words such as "best practice", "proven" and
   "should always" stay out, except inside a labelled quote of an official page.
5. **The checker checks shape only.** It never runs a command, never executes or
   imports a skill's content, never judges whether a skill is good, never edits a
   file, never reaches the network. Do not add a rule that looks at meaning.
   Rule identifiers (SK1 to SK9, SP1) appear in the checker, in
   `docs/CHECKER.md`, `docs/GROUNDS.md` and in test and fixture names; change all
   of them together.
6. **One bad fixture and one passing test per rule.** A new rule comes with a
   fixture under `tests/fixtures/` named for the rule and a test whose name
   contains the rule identifier. Fixtures are invented from the rules: never copy
   or paraphrase a real skill.
7. **Defaults are the official limits.** The stricter conventions (a short
   description starting "Use when", a "When to Use" section, a body-size range)
   are opt-in flags and are labelled as one setup's conventions. The checker
   leaves alone what Hermes's own advisory linter already warns on.
8. **Tag every Hermes sentence.** A sentence that says what Hermes does carries
   `[docs: ID]` or `[help: ID]` with an ID defined in `docs/GROUNDS.md`, or
   `[convention]` or `[observed]`. Every inline `` `hermes ...` `` span outside
   code fences sits on a line with such a tag. `scripts/doccheck.py` checks the
   mechanical part; you check the prose.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses (examples use `example.com` and documentation ranges), chat ids,
   bot handles, model assignments, tokens, or names of anyone's real skills,
   profiles or tools. The maintainer's handle appears only in `LICENSE`. Do not
   leave a worker's `report.md` or any scratch file in the tree.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every document says "tested on Hermes only; other targets follow the
    vendors' documented conventions and are untested", on one line, and names the
    Hermes version read. Every outside claim has a row in `docs/GROUNDS.md` with a
    URL, an access date and a quote that exists on the page. Check each quote
    against the page itself, copy it word for word, and never edit one to make it
    fit. Never write that the documentation lacks a feature until you have
    searched the whole documentation set and named what you searched.
11. **Never write in a doc what did not happen.** Output shown in a doc was
    produced by running the command on the committed fixtures; if you change the
    checker or a fixture, run it again and quote what it prints. Hermes commands
    that list, create, change or delete anything are not shown; only `--help` and
    `--version` are.
12. **Keep the sibling pages separate.** This page may link to other toolkit
    pages as related reading. Do not copy a passage of 20 or more words from
    them, and do not make this page require another.
13. **No persona.** No document names an agent, a voice, a look or a pronoun for
    an agent. Say operator, adopter, agent and skill.
14. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
SC_STRICT=1 bash scripts/check.sh
SC_STRICT=1 SC_STRICT_AGENTS=1 bash scripts/check.sh
```

The first runs, in order: the unit tests; a smoke run of the checker over the
clean fixture and each bad fixture; the documents (the tested-on sentence on one
line, relative links resolve); the tag check; the privacy scan; and a hygiene
check for stray files. The second also demands the complete set of files. The
third also demands this file. To run the tests alone:

```
python3 -I -B -m unittest discover -s tests -t .
```

**Privacy gate.** The scanner holds no word list: the maintainer keeps a
private terms file (one term per line) outside this repository and never stores
it here. Run:

```
SC_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

Without the variable the scan still runs on its built-in secret, email,
private-address and home-path patterns. Do not "fix" a finding by editing the
scanner or its patterns; remove the offending text. Tests of the scanner prove
its behaviour; they must not contain the words a terms file would hold.

## Style

- Plain, complete sentences. Short paragraphs. An abstract at the top of every
  guide. Translate jargon on first use.
- Every command shown in a document is one that was run on the fixtures, or a
  `--help` or `--version` line grounded in `docs/GROUNDS.md`.
- Link to the official Hermes and Agent Skills pages rather than restating their
  figures; quote a figure only with its row in `docs/GROUNDS.md`.
- A terminal display may mask text after a secret-looking header name. Before
  calling such a line malformed, test its bytes; never retype a line because it
  looks broken.
- Commits are small, with conventional messages (`docs: ...`, `fix(checker): ...`).
  One change per commit.
- This repository's own `CHANGELOG.md` records releases of the page, by
  version. It is not an operations log.
- Keep the documents, the fixtures and `docs/GROUNDS.md` in step. If a rule, an
  exit code, a flag or an output format changes, update every document that
  cites it, and re-run the quoted outputs.
