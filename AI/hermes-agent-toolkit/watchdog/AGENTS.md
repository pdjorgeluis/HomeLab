# AGENTS.md — working on watchdog

Instructions for AI agents and people who change this repository. (To *decide
whether to run the linked watchdog*, see `docs/ADOPTION.md`. To *arm it*, see
`docs/ARMING.md`. For the incident behind the lessons, see `docs/INCIDENT.md`.)

**Abstract.** This repo holds a documentation page, not a tool. It links to one
separate public repository (`github.com/pdjorgeluis/hermes-provider-watchdog`,
described at commit 8d47ca7) that watches a Hermes install for failing model
requests, and it adds what that repository lacks: a fit guide, a read-only
decision table, an account of what arming costs, and the lessons of one
incident. It copies no code from the linked repository. Its only code is the
check script, a documentation checker and a privacy scanner, in Python standard
library and shell. Keep it that way: no dependencies, hermetic tests, no private
data, no persona. Run `bash scripts/check.sh` before every commit; it must print
`ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `README.md` what the linked repository is, what this page adds, the snapshot.
- `docs/` guides: `ADOPTION.md` (fit, costs, alternatives, the decision table),
  `ARMING.md` (dry run, what arming allows, what a restart costs), `INCIDENT.md`
  (one setup's rate wall and seven lessons), `GROUNDS.md` (every outside claim,
  every `--help` text and every fact read from the snapshot, with its source),
  `PRIVACY.md` (what the linked repository reads and writes).
- `scripts/check.sh` runs every check; `scripts/doccheck.py` the document and
  tag checks; `scripts/privacy-scan.py` the privacy gate.
- `tests/` hermetic tests of those three scripts.
- `NOTICE.md`, `LICENSE`, `CHANGELOG.md`.

## Rules

1. **Python 3.10+ standard library only.** No pip dependencies. Windows is
   unsupported.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. A test builds its own scratch tree from nothing; it must not depend on
   what the repository holds. The one exemption is a terms file named by
   `WD_TERMS_FILE`.
4. **Copy no code.** Do not paste or closely paraphrase the linked repository's
   scripts, and do not reproduce a run of 40 or more characters of either one.
   Describe what the scripts do in your own words, from reading them.
5. **Describe one snapshot only.** The page describes the linked repository at
   the commit named in `README.md` and nothing later, and never any private
   copy. If you move to a newer commit, re-read the code, re-run its test suite
   from a scratch copy with an empty home folder, and update `docs/GROUNDS.md`
   rows OBS1 to OBS18 and every citation of line numbers together.
6. **Tag every Hermes sentence.** A sentence that says what Hermes does carries
   `[docs: ID]` or `[help: ID]` with an ID defined in `docs/GROUNDS.md`, or
   `[convention]` or `[observed]`. Every inline `` `hermes ...` `` span outside
   code fences sits on a line with such a tag. `scripts/doccheck.py` checks the
   mechanical part; you check the prose.
7. **Everything here is a recommendation.** Do not claim a measured benefit: the
   linked repository has none, and neither has this page. Do not state any
   provider's limits as fact without a vendor quote; the incident's figures are
   one setup's observations and are labelled so.
8. **The decision table is read-only.** Its rows may print or read; none
   restarts, stops, starts, enables, kills or edits anything. Arming appears
   only in `docs/ARMING.md`, after a dry-run period, and the page links the
   linked repository's own runbook without copying its commands.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses (examples use `example.com` and documentation ranges), chat ids,
   bot handles, model assignments or tokens. The maintainer's handle appears
   only in the linked URL and in `LICENSE`. Secrets never appear in a doc, a test
   or a commit message. Do not leave a worker's `report.md` or any scratch file
   in the tree.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every document says "tested on Hermes only; other targets follow the
    vendors' documented conventions and are untested", on one line. Every
    outside claim has a row in `docs/GROUNDS.md` with a URL, an access date and
    a quote that exists on the page. Check each quote against the page itself,
    copy it word for word, and never edit one to make it fit (no changed
    spellings, no joined sentences without an ellipsis). Never write that the
    documentation lacks a feature until you have searched the whole
    documentation set and named what you searched.
11. **Never write in a doc what did not happen.** Output shown in a doc was
    produced by running the command. Hermes commands that list, create, change
    or delete anything are not run for this page; only `--help` and `--version`
    are. A command the page shows but did not run is labelled so.
12. **Keep the sibling pages separate.** This page may link to other toolkit
    pages as related reading. Do not copy a passage of 20 or more words from
    them, and do not make this page require another.
13. **No persona.** No document names an agent, a voice, a look or a pronoun for
    an agent. Say operator, adopter, agent, profile, gateway and provider.
14. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so, and never any change to the linked repository from here.

## Checks

```
bash scripts/check.sh
WD_STRICT=1 bash scripts/check.sh
WD_STRICT=1 WD_STRICT_AGENTS=1 bash scripts/check.sh
```

The first runs, in order: the unit tests of the three scripts; the documents
(the tested-on sentence on one line, relative links resolve); the tag check
(every tag reference names an ID defined in `docs/GROUNDS.md`, and every
`` `hermes ...` `` span carries a tag); the privacy scan; and a hygiene check
for stray files. The second also demands the complete set of files. The third
also demands this file. To run the tests alone:

```
python3 -I -B -m unittest discover -s tests -t .
```

**Privacy gate.** The scanner holds no word list: the maintainer keeps a
private terms file (one term per line) outside this repository and never stores
it here. Run:

```
WD_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

Without the variable the scan still runs on its built-in secret, email,
private-address and home-path patterns. Do not "fix" a finding by editing the
scanner or its patterns; remove the offending text. Tests of the scanner prove
its behaviour; they must not contain the words a terms file would hold.

## Style

- Plain, complete sentences. Short paragraphs. An abstract at the top of every
  guide. Translate jargon on first use.
- Every command shown in a document is one that was run, one that appears in the
  linked repository's own documentation, or one grounded in a quoted page and
  labelled untested.
- Link to the official Hermes pages rather than restating their flags;
  `docs/GROUNDS.md` holds the `--help` text that was read.
- A terminal display may mask text after a secret-looking header name. Before
  calling such a line malformed, test its bytes; never retype a line because it
  looks broken.
- Commits are small, with conventional messages (`docs: ...`, `fix(check): ...`).
  One change per commit.
- This repository's own `CHANGELOG.md` records releases of the page, by
  version. It is not an operations log.
- Keep the documents and `docs/GROUNDS.md` in step. If a figure, a line number
  or a command changes, update every document that cites it.
