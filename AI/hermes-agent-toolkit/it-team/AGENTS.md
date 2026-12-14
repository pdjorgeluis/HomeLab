# AGENTS.md — working on it-team

Instructions for AI agents and people who change this repository. (To *install*
the skills, see `docs/AGENT-INSTALL.md` instead. To *decide whether the method
suits you*, see `docs/ADOPTION.md`. To *use* it, see `docs/METHOD.md` and
`docs/OPERATIONS.md`.)

**Abstract.** This repo holds a proposal for running a small IT operations team
of agent profiles over a self-hosted lab, with a human who approves: the method
(roles, risk tiers, gates, restore points, plan and apply records), a
shape-only checker for those records, templates, neutral role charters, a
fictional worked example, a read-only fit assessment, nine product skills and
an installer. It is pure Python standard library and Markdown. Keep it that
way: no dependencies, hermetic tests, no private data, no persona, and a
checker that checks shape and never judges. Run `bash scripts/check.sh` before
every commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/it-team/plancheck.py` the checker (one file).
- `tools/it-team/skills/<name>/SKILL.md` thirteen skills: four method skills
  (`it-tiers-and-gates`, `it-lead-routing`, `it-operator-card`, `it-team-fit`)
  and nine product skills (`it-proxmox`, `it-opnsense`, `it-dns-and-proxy`,
  `it-zero-trust-access`, `it-truenas`, `it-docker-stacks`, `it-home-assistant`,
  `it-backup-restore`, `it-linux-host`).
- `tools/it-team/templates/` the unfilled plan and apply templates, the card,
  decision-request, tier-table and runbooks-README templates, and `roles/` with
  six neutral charters. `tools/it-team/example/` an invented lab whose records
  must pass the checker.
- `tools/it-team/tests/` checker tests; `fixtures/bad/` holds one bad fixture
  per rule, `fixtures/good/` passing records.
- `install.py` installer (skills only, a per-skill `-alt` fallback name on a
  name collision, a manifest, dry run, uninstall); its tests and the scanner's
  are in `tests/`.
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides: `ADOPTION.md` (fit), `METHOD.md`, `OPERATIONS.md`,
  `PRODUCTS.md`, `ROLES.md`, `GROUNDS.md` (every outside claim and every command
  statement with its source), `INSTALL.md`, `AGENT-INSTALL.md`, `PRIVACY.md`,
  `TARGETS.md`.

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported and documented as such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. A test of `scripts/check.sh` builds its own scratch tree; it must not
   depend on what the repository holds. The one exemption is a terms file named
   by `IT_TERMS_FILE`.
4. **The checker checks shape only.** It never runs a command, never judges
   whether a command is real or safe, never contacts a product, never proves a
   backout works, and writes nothing. Do not add a rule that looks at the
   meaning of a plan. Rule identifiers (P1 to P9, A1 to A6, S1) appear in the
   checker, in `docs/METHOD.md` and `docs/OPERATIONS.md`, and in test and
   fixture names; change all of them together.
5. **One bad fixture and one passing test per rule.** A new rule comes with a
   fixture under `fixtures/bad/` named for the rule and a test whose name
   contains the rule identifier.
6. **The templates must fail, the example must pass.** The unfilled plan and
   apply templates are rejected (exit 1; without a file-name suffix or `--as`
   they exit 2); every record in `tools/it-team/example/` passes.
7. **No persona.** No role, charter, skill or document has a name, a voice, a
   look, a relationship or a pronoun for an agent. Charters are job
   descriptions in the second person. Say lead, operator, reviewer and human.
8. **Everything is a proposal.** Every tier, role, threshold and default is a
   changeable default. Do not write a sentence that makes one a requirement, and
   do not claim a measured benefit: the project has none (see
   `docs/ADOPTION.md`). A skill, a charter or a checker enforces nothing; say so
   where it matters, and keep the convention-versus-tooling table in
   `docs/METHOD.md` true.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses (examples use the documentation ranges 192.0.2.0/24 and
   `example.com`), chat ids, bot handles, model assignments or tokens. Secrets
   never appear in a doc, a test or a commit message. Do not leave a worker's
   `report.md` or any scratch file in the tree.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every user-facing document says "tested on Hermes only; other targets follow
    the vendors' documented conventions and are untested", on one line. Every
    outside claim and every product command in a skill has a row in
    `docs/GROUNDS.md` with a URL, an access date and a quote that exists on the
    page, or is marked as a paraphrase or an inference. Check each quote against
    the page itself, copy it word for word, and never edit one to make it fit
    (no changed spellings, no joined sentences without an ellipsis). Never write
    that a vendor documents no X until you have searched the vendor's whole
    documentation set and named the pages; a third-party page on a vendor's site
    is not vendor documentation. Skill commands are labelled "not run against
    your version".
11. **Skills.** Names start with `it-`; frontmatter `name` equals the folder;
    `description` is at most 60 characters in the form "Use when ..."; a skill
    is 700 to 1,300 words and states what it does not do. No skill step has an
    agent run a destructive action: T3 appears only as "prepare the runbook; the
    human runs it". Skills cannot be gated on provider or model; they are text.
12. **Never write in an example what did not happen.** Output shown in a doc was
    produced by running the command; if you change the tool, a fixture or an
    example, run it again and quote what it prints.
13. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
IT_TEAM_STRICT=1 bash scripts/check.sh
```

The first runs, in order: the unit tests (checker rules, command line,
templates, example, installer, scanner, and the check script itself); the
invented example; good fixtures, rejected templates, exit codes 1 and 2; every
bad fixture prints its own rule id; an import check that only standard-library
modules are used; the skills (frontmatter, name, description length); the
documents (the tested-on sentence on one line, relative links resolve); the
templates and charters; the privacy scan; an installer round trip on a scratch
folder (dry run writes nothing, install, uninstall leaves nothing); and a
hygiene check for stray files. The second also demands the complete set: the
README, the ten documents, thirteen skills and all templates. To run one suite:

```
python3 -I -B -m unittest discover -s tools/it-team/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the
gate scans this project's files only, never the outer repository's history. The
scanner holds no word list: the maintainer keeps a private terms file (one term
per line) outside this repository and never stores it here. Run:

```
IT_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

The scan fails if any term, or anything that looks like a secret, an email, a
private address or a home path, appears in a file. Do not "fix" a finding by
editing the scanner or its patterns; remove the offending text. Tests of the
scanner prove its behaviour; they must not contain the words a terms file would
hold.

## Style

- Plain, complete sentences in docs. Short paragraphs. An abstract at the top of
  every guide. Translate jargon on first use.
- Every command shown in a document is one that was run, one that appears in the
  code, or one grounded in a quoted vendor page and labelled untested. If you
  cannot ground it, do not show it.
- Link to the official Hermes pages for profiles, the board and approvals. Do
  not restate their flags or behaviour here; GROUNDS holds the `--help` lines
  that were read.
- A terminal display may mask text after a secret-looking header name. Before
  calling such a line malformed, test its bytes (count the quote characters, use
  a regular expression); never retype a line because it looks broken.
- Commits are small, with conventional messages (`feat(checker): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version. It is not a lab changelog.
- Keep `docs/METHOD.md`, `docs/OPERATIONS.md`, the templates and the checker in
  step. If a rule, an exit code or an output format changes, update the guides,
  the example and the tests together.
