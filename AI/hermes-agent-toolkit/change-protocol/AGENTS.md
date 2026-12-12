# AGENTS.md — working on change-protocol

Instructions for AI agents and people who change this repository. (To *install*
change-protocol, see `docs/AGENT-INSTALL.md` instead. To *use* the method on
your own setup, see `docs/WORKFLOW.md`.)

**Abstract.** This repo holds a method for changing an agent setup, a
shape-only checker for its records, an installer, templates, a fictional worked
example and an installable skill, all in pure Python standard library and
Markdown. Keep it that way: no dependencies, hermetic tests, no private data,
and a checker that checks shape and never judges. Run `bash scripts/check.sh`
before every commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/changeprotocol/chgcheck.py` the checker (one file).
- `tools/changeprotocol/SKILL.md` the skill; `templates/` the two unfilled
  templates; `example/` a fictional changelog and runbooks that must pass.
- `tools/changeprotocol/tests/` checker tests: `fixtures/bad/` holds one bad
  fixture per rule, `fixtures/good/` holds passing records.
- `install.py` installer; its tests, and the privacy scanner's, are in `tests/`.
- `lib/` is an empty package kept for shared code; nothing needs it yet.
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides. `docs/TARGETS.md` records what is verified per target.

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported and documented as such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. The one exemption is a terms file named by `CP_TERMS_FILE`.
4. **The checker checks shape only.** It never runs a command, never judges
   whether a command is real or safe, and writes nothing. Do not add a rule that
   looks at placeholder text or at whether a runbook path exists. Rule
   identifiers (E1 to E4, C1, C2, R1 to R5) appear in the checker, in
   `docs/WORKFLOW.md` and in test names; change all three together.
5. **One bad fixture and one passing test per rule.** A new rule comes with a
   fixture under `fixtures/bad/` named for the rule, and a test whose name
   contains the rule identifier.
6. **The templates must fail, the example must pass.** The two templates are
   unfilled on purpose and the checker must reject them (exit 1). The example
   changelog and every file in `example/runbooks/` must pass.
7. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses, chat ids or tokens. Examples use obvious fakes (`~/agent-setup`,
   `example.com`). Secrets never appear in a record, a test or a commit message.
8. **Say what is tested.** Only Hermes is tested. Every user-facing document
   says "tested on Hermes only; other targets follow the vendors' documented
   conventions and are untested", on one line. Do not claim a target works
   until it has been run and recorded in `docs/TARGETS.md`. `scripts/check.sh`
   fails if a document lacks that sentence or links to a file that does not
   exist.
9. **Never write in the example what did not happen.** The worked example's
   commands and results were run on a throwaway copy; if you change it, run the
   commands again and quote what they print.
10. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
```

runs, in order: the checker's unit tests and the installer and scanner tests;
shell assertions on the exit codes (templates exit 1, a missing path and a
directory exit 2, an empty file exits 1); the worked example; an import check
that only standard-library modules are used; the privacy scan; an installer
round trip on a scratch folder (dry run writes nothing, install, uninstall
leaves nothing); and the documentation check (relative links resolve, every
document carries the tested-on sentence). To run one suite:

```
python3 -I -B -m unittest discover -s tools/changeprotocol/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the gate scans this project's files only, never the outer repository's history. The maintainer keeps a private terms file (one term per line)
outside this repository. Never store it here. Run:

```
CP_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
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
- Commits are small, with conventional messages (`feat(checker): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version. It is not a setup changelog, so it does not use the entry format that
  the checker accepts.
- Keep `docs/WORKFLOW.md` in step with the checker. If the checker's output
  format, exit codes or rules change, update the guide and the tests together.
