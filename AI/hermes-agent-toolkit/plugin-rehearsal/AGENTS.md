# AGENTS.md — working on plugin-rehearsal

Instructions for AI agents and people who change this repository. (To *decide
whether to use the page*, see `docs/ADOPTION.md`. For the method, see
`docs/METHOD.md`. For the single observations, see `docs/PITFALLS.md`.)

**Abstract.** This repo holds a short proposal, in documents only, for trying a
Hermes plugin on a throwaway clone of a profile before installing it into a live
one. It is a proposal, not a definitive way to try a plugin, and no measurement
shows that rehearsing a plugin on a clone makes adopting it safer. It has no tool
of its own: its only code is a check script, a documentation checker and a
privacy scanner, in Python standard library and shell. Keep it that way: no
dependencies, hermetic tests, no private data, no persona. Run
`bash scripts/check.sh` before every commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `README.md` what the page is, what it is not, requirements.
- `docs/` guides: `ADOPTION.md` (official guidance first, fit, alternatives, the
  decision table), `METHOD.md` (eight options, each with its alternative),
  `PITFALLS.md` (single observations from one setup), `GROUNDS.md` (every
  outside quote, every `--help` text, the account behind each observation),
  `PRIVACY.md`.
- `scripts/check.sh` runs every check; `scripts/doccheck.py` the document, tag
  and destructive-block checks; `scripts/privacy-scan.py` the privacy gate.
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
   folder. A test builds its own tree from nothing; it must not depend on what
   the repository holds. The one exemption is a terms file named by
   `PR_TERMS_FILE`.
4. **It is a proposal, and it says so.** Each of `README.md`,
   `docs/ADOPTION.md`, `docs/METHOD.md` and `docs/PITFALLS.md` carries, on one
   line, the sentence "This page is a proposal, not a definitive way to try a
   plugin. No measurement shows that rehearsing a plugin on a clone makes
   adopting it safer." Never write or hint that the method is safer, better, an
   improvement or the way to do it, unless a measurement is published here.
   Phrase every step as an option with its alternative. Words such as "best
   practice", "proven" and "should always" stay out, except inside a labelled
   quote of an official page or help text.
5. **Scope.** The page is about trying a plugin on a throwaway profile, and by
   extension a toolset, skill or workflow change, in one paragraph. It is not
   about rehearsing a Hermes version update, and it carries no result of anyone's
   trial as evidence.
6. **Show commands unrun.** A command in a document is shown unrun and labelled
   so, except `--help` and `--version` lines. The one `hermes profile delete`
   block sits in a fence directly under a line that contains the word DESTRUCTIVE,
   uses a placeholder name, never contains `-y` or `--yes`, and the page says the
   operator runs it, not an agent reading the page. `scripts/doccheck.py` checks
   this; a captured help block in `docs/GROUNDS.md` is exempt.
7. **Tag every Hermes sentence.** A sentence that says what Hermes does carries
   `[docs: ID]` or `[help: ID]` with an ID defined in `docs/GROUNDS.md`, or
   `[convention]` or `[observed]`. Every inline `` `hermes ...` `` span outside
   code fences sits on a line with such a tag. `scripts/doccheck.py` checks the
   mechanical part; you check the prose.
8. **The decision table is read-only.** Its rows may print or read; none
   installs, creates, enables, removes or deletes anything. Every row is shown
   unrun with its help block or convention named.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses (examples use `example.com` and documentation ranges), chat ids,
   bot handles, model assignments, tokens, or names of anyone's real profiles,
   plugins or workers. The maintainer's handle appears only in `LICENSE`. Do not
   leave a worker's `report.md` or any scratch file in the tree.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every document carries the tested-on sentence on one line and names the
    Hermes version read. Every outside claim has a row in `docs/GROUNDS.md` with a
    URL, an access date and a quote that exists on the page; every help block
    equals the installed `--help` text. Check each quote against the page itself,
    copy it word for word, and never edit one to make it fit. Never write that the
    documentation lacks a feature until you have searched the whole documentation
    set and named what you searched.
11. **Never write in a doc what did not happen.** Output shown in a doc was
    produced by running the command. Hermes commands that list, create, install,
    export or delete anything are not run for this page; only `--help` and
    `--version` are.
12. **Keep the sibling pages separate.** This page may link to other toolkit
    pages as related reading. Do not copy a passage of 20 or more words from
    them, and do not make this page require another.
13. **No persona.** No document names an agent, a voice, a look or a pronoun for
    an agent. Say operator, adopter, agent, profile and plugin.
14. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
PR_STRICT=1 bash scripts/check.sh
PR_STRICT=1 PR_STRICT_AGENTS=1 bash scripts/check.sh
```

The first runs, in order: the unit tests; the documents (the tested-on sentence
on one line, relative links resolve, the destructive-block rule); the tag check;
the privacy scan; and a hygiene check for stray files. The second also demands
the complete set of files. The third also demands this file. To run the tests
alone:

```
python3 -I -B -m unittest discover -s tests -t .
```

**Privacy gate.** The scanner holds no word list: the maintainer keeps a
private terms file (one term per line) outside this repository and never stores
it here. Run:

```
PR_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
python3 -I -B scripts/privacy-scan.py --terms-file /path/to/terms.txt
```

Without the variable the scan still runs on its built-in secret, email,
private-address and home-path patterns. Do not "fix" a finding by editing the
scanner or its patterns; remove the offending text. Tests of the scanner prove
its behaviour; they must not contain the words a terms file would hold.

## Style

- Plain, complete sentences. Short paragraphs. An abstract at the top of every
  guide. Translate jargon on first use.
- Link to the official Hermes pages rather than restating their figures; quote a
  figure only with its row in `docs/GROUNDS.md`.
- A terminal display may mask text after a secret-looking header name. Before
  calling such a line malformed, test its bytes; never retype a line because it
  looks broken.
- Commits are small, with conventional messages (`docs: ...`, `fix(check): ...`).
  One change per commit.
- This repository's own `CHANGELOG.md` records releases of the page, by
  version. It is not an operations log.
- Keep the documents and `docs/GROUNDS.md` in step. If a command, a figure or a
  help text changes, update every document that cites it.
