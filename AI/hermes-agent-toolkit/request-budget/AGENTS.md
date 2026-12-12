# AGENTS.md — working on request-budget

Instructions for AI agents and people who change this repository. (To *install*
the skills, see `docs/AGENT-INSTALL.md` instead. To *use* the method, see
`README.md` and `docs/WORKFLOW.md`.)

**Abstract.** This repo holds a method for spending fewer model requests and
tokens per task, three installable skills (a provider-neutral core and two
situational siblings), a small measuring tool for Hermes agent logs, and an
installer, all in pure Python standard library and Markdown. Keep it that way:
no dependencies, hermetic tests, no private data, and a tool that counts and
never judges. Run `bash scripts/check.sh` before every commit; it must print
`ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/request-budget/reqcount.py` the measuring tool (one file).
- `tools/request-budget/skills/<name>/SKILL.md` the three skills:
  `request-budget`, `request-budget-claude`, `request-budget-capped-tier`.
- `tools/request-budget/tests/` tool and installer tests, with `fixtures/`.
- `examples/` synthetic logs only: `reqcount-sessions.log` and
  `real-format.log`. Never put a real log line here.
- `install.py` installer (three skills, a per-skill `-alt` fallback name on a
  name collision, a manifest, dry run, uninstall).
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides. `docs/TARGETS.md` records what is verified per target and
  `docs/WORKFLOW.md` holds the method and the Grounds table.

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported and documented as such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. The one exemption is a terms file named by `RB_TERMS_FILE`.
4. **The tool counts; it never judges.** `reqcount.py` reads only the file it
   is given, writes nothing and decides nothing about whether a session was
   good. Do not add a mode that fails a build on a number. Parser rules (P3 to
   P6, Q1 to Q4) appear in the tool, in `docs/WORKFLOW.md` and in test names;
   change all three together.
5. **One fixture and one passing test per rule.** A new parser rule comes with
   a fixture and a test whose name contains the rule identifier.
6. **Fixtures are synthetic.** Invent every session id, timestamp and number.
   A real log line, id or timestamp never enters a fixture, an example, a doc
   or a commit message. If you need to try the tool on a real log, report only
   aggregates (a line count, a `RESULT:` line).
7. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses, chat ids or tokens. Examples use obvious fakes (`example.com`,
   `demo-7`). Secrets never appear in a doc, a test or a commit message.
8. **Say what is tested, and cite what you claim.** Only Hermes is tested.
   Every user-facing document says "tested on Hermes only; other targets follow
   the vendors' documented conventions and are untested", on one line. Every
   outside claim in `docs/WORKFLOW.md` has a URL, an access date and a quote
   that exists on the page; a claim you cannot find on the page is dropped.
   Claude Code commands are labelled as Claude Code's, never presented as
   Hermes commands. `scripts/check.sh` fails if a document lacks the sentence
   or links to a file that does not exist.
9. **Never write in an example what did not happen.** Output shown in a doc was
   produced by running the tool; if you change the tool or a fixture, run it
   again and quote what it prints.
10. **Skills cannot be gated on provider or model.** Hermes can show or hide a
    skill by tools and by operating system, not by provider. Each skill states
    its trigger in plain words ("load me when ...") and its description stays
    within 60 characters in the form "Use when ...".
11. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
```

runs, in order: the tool's and the installer's unit tests; the older synthetic
fixture and the real-format fixture, each compared line by line; an import
check that only standard-library modules are used; the privacy scan; the
documentation check (relative links resolve, every document carries the
tested-on sentence); and an installer round trip on a scratch folder (dry run
writes nothing, install, uninstall leaves nothing). To run one suite:

```
python3 -I -B -m unittest discover -s tools/request-budget/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the
gate scans this project's files only, never the outer repository's history. The
maintainer keeps a private terms file (one term per line) outside this
repository. Never store it here. Run:

```
RB_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

The scan fails if any term, or anything that looks like a secret, an email, a
private address or a home path, appears in a file, in a commit's patch text or
in a commit message. Do not "fix" a finding by editing the scanner or its
patterns; remove the offending text.

## Style

- Plain, complete sentences in docs. Short paragraphs. An abstract at the top of
  every guide. Translate jargon on first use.
- Every command shown in a document is one that was run or one that appears in
  the code. If you cannot run it, do not show it, or say it is untested.
- Commits are small, with conventional messages (`feat(reqcount): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version.
- Keep `docs/WORKFLOW.md` in step with the tool. If the output format, exit
  codes or parser rules change, update the guide and the tests together.
