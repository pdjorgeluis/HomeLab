# AGENTS.md — working on delegation

Instructions for AI agents and people who change this repository. (To *install*
the skills, see `docs/AGENT-INSTALL.md` instead. To *decide whether the method
suits you*, see `docs/ADOPTION.md`. To *use* it, see `docs/CONTRACT.md` and
`docs/TEAMS.md`.)

**Abstract.** This repo holds a proposal for layered delegation among agents (a
coordinator, leads and their teams, handing each other cards), the documents
that let an adopter's own agents judge whether it fits them, three installable
skills, card and gate templates, worked examples, a shape-only checker for card
files and an installer, all in pure Python standard library and Markdown. Keep
it that way: no dependencies, hermetic tests, no private data, and a checker
that checks shape and never judges. Run `bash scripts/check.sh` before every
commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/delegation/cardcheck.py` the checker (one file).
- `tools/delegation/skills/<name>/SKILL.md` the three skills:
  `delegation-coordinator`, `delegation-lead`, `delegation-fit`.
- `tools/delegation/templates/` the unfilled card and gate templates and the
  decision table; `tools/delegation/example/` fictional cards and a gate that
  must pass the checker.
- `tools/delegation/tests/` checker, installer and scanner tests; `fixtures/`
  holds one bad fixture per rule plus edge cases, all Markdown.
- `install.py` installer (three skills, a per-skill `-alt` fallback name on a
  name collision, a manifest, dry run, uninstall).
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides: `ADOPTION.md` (Part C, fit), `CONTRACT.md` (Part A),
  `TEAMS.md` (Part B), `GROUNDS.md` (every outside claim and every command
  statement with its source), `INSTALL.md`, `AGENT-INSTALL.md`, `PRIVACY.md`,
  `TARGETS.md` (what is verified per target).

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported and documented as such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. The one exemption is a terms file named by `DG_TERMS_FILE`.
4. **The checker checks shape only.** It never runs a command, never judges
   whether a command is real or whether `solo` or `team` was the right choice,
   never checks that a lane or role exists, and writes nothing. Do not add a
   rule that looks at the meaning of a card. Rule identifiers (D1 to D5, G1)
   appear in the checker and in test names, and `docs/ADOPTION.md` C7 and
   `docs/CONTRACT.md` describe the same rules in words; change all of them
   together.
5. **One bad fixture and one passing test per rule.** A new rule comes with a
   fixture named for the rule and a test whose name contains the rule
   identifier. Fixtures are Markdown, never `.log` files.
6. **The templates must fail, the examples must pass.** The unfilled card and
   gate templates are rejected by the checker (exit 1); every example card and
   gate passes it.
7. **Everything is a proposal.** Every name, role, lane, threshold and number in
   the docs and skills is labelled as an example or a changeable default. Do not
   write a sentence that makes one of them a requirement, and do not claim a
   measured benefit: the project has none (see `docs/ADOPTION.md` C7).
8. **Generic words only.** Say coordinator, lead, team member and human. Role
   names such as scout, builder, verifier and gate appear only as labelled
   examples. Do not describe any particular setup or persona.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses, chat ids, bot handles, model assignments or tokens. Examples use
   obvious fakes. Secrets never appear in a doc, a test or a commit message.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every user-facing document says "tested on Hermes only; other targets follow
    the vendors' documented conventions and are untested", on one line. Every
    outside claim in `docs/GROUNDS.md` has a URL, an access date and a quote that
    exists on the page; a claim you cannot find on the page is dropped or
    marked as a paraphrase. Check each quote against the page itself and never
    edit a quote to make it fit. `scripts/check.sh` fails if a document lacks the
    sentence or links to a file that does not exist.
11. **Never write in an example what did not happen.** Output shown in a doc was
    produced by running the command; if you change the tool, a fixture or an
    example, run it again and quote what it prints.
12. **Skills cannot be gated on provider or model.** Hermes can show or hide a
    skill by tools and by operating system, not by provider. Each skill states
    its trigger in plain words and its description stays within 60 characters in
    the form "Use when ...". The skills are text: they give a model a procedure
    and do not enforce it.
13. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
```

runs, in order: the checker's, installer's and scanner's unit tests; shell
assertions on the exit codes (templates exit 1, a missing path and a directory
exit 2, an empty file exits 1); the worked examples; an import check that only
standard-library modules are used; the privacy scan; an installer round trip on
a scratch folder (dry run writes nothing, install, uninstall leaves nothing);
and the documentation check (relative links resolve, every document carries the
tested-on sentence). To run one suite:

```
python3 -I -B -m unittest discover -s tools/delegation/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the
gate scans this project's files only, never the outer repository's history. The
scanner holds no word list: the maintainer keeps a private terms file (one term
per line) outside this repository and never stores it here. Run:

```
DG_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

The scan fails if any term, or anything that looks like a secret, an email, a
private address or a home path, appears in a file. Do not "fix" a finding by
editing the scanner or its patterns; remove the offending text.

## Style

- Plain, complete sentences in docs. Short paragraphs. An abstract at the top of
  every guide. Translate jargon on first use.
- Every command shown in a document is one that was run or one that appears in
  the code. If you cannot run it, do not show it, or say it is untested.
- Link to the official Hermes pages for the board and for profiles. Do not
  restate their flags or behaviour here.
- Commits are small, with conventional messages (`feat(checker): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version.
- Keep `docs/ADOPTION.md` and the checker in step. If the card shape, the exit
  codes or the rules change, update the guides, the examples and the tests
  together.
