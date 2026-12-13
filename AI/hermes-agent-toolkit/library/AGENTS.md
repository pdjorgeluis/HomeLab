# AGENTS.md — working on library

Instructions for AI agents and people who change this repository. (To *install*
the skills, see `docs/AGENT-INSTALL.md` instead. To *decide whether the method
suits you*, see `docs/ADOPTION.md`. To *use* it, see `docs/METHOD.md` and
`docs/OPERATIONS.md`; for the optional server and hook, `docs/SERVER.md`.)

**Abstract.** This repo holds a proposal for keeping a compiled markdown
knowledge base that agents maintain (raw sources, compiled pages, a schema, an
index and a log), the documents that let an adopter's own agents judge whether
it fits them, three installable skills, templates, a small invented example
library, an ingest tool, a lint, a scaffold command, and an optional read-only
search server with a session-start hook. Everything is pure Python standard
library and Markdown except that one server. Keep it that way: hermetic tests,
no private data, and tools that act only where they say they act. Run
`bash scripts/check.sh` before every commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/library/ingest.py` files a source into `raw/` (immutable, dated,
  stamped with a body-only sha256). `tools/library/lint.py` is the lint.
  `tools/library/init.py` scaffolds an empty library from `templates/`.
- `tools/library/libserver/` the optional read-only server: `core.py` and
  `cli.py` (standard library), `server.py` (needs the third-party `mcp`
  package) and `session-inject.sh`, the first-turn hook.
- `tools/library/skills/<name>/SKILL.md` the three skills: `library-curate`,
  `library-ask`, `library-fit`.
- `tools/library/templates/` the schema, front door, index, log and page, raw
  and audit-note templates. `tools/library/example/library/` an invented
  library that must pass the lint.
- `tools/library/tests/` unit tests; `fixtures/` holds one tiny library per
  lint check.
- `install.py` installer for the three skills only (a per-skill `-alt`
  fallback name on a name collision, a manifest, dry run, uninstall).
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides: `ADOPTION.md` (fit), `METHOD.md`, `OPERATIONS.md`,
  `SERVER.md`, `GROUNDS.md` (every outside claim and every command statement
  with its source), `INSTALL.md`, `AGENT-INSTALL.md`, `PRIVACY.md`,
  `TARGETS.md` (what is verified per target).

## Rules

1. **Python 3.10+ standard library only, with one exception.** The server in
   `tools/library/libserver/server.py` needs the third-party `mcp` package. It
   is imported lazily inside a function, nothing else may import it, and every
   test of it is skipped with a clear message when the package is missing. The
   server package is named `libserver`, never `mcp`, which would shadow the
   real package. Windows is unsupported and documented as such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. The live smoke test of the server runs only when `mcp` is importable
   and talks to 127.0.0.1 on a spare port. The one exemption for the real
   environment is a terms file named by `LB_TERMS_FILE`.
4. **The tools act only where they say.** `ingest.py` writes only under
   `raw/` and never overwrites a file with a different body. `lint.py` changes
   files only with `--fix`. `init.py` never overwrites an existing file. The
   server and the hook write nothing into a library and bind to 127.0.0.1 only.
   The installer touches skills only and never edits a configuration file, a
   service or a hook.
5. **One fixture and one passing test per check.** The lint's eight checks
   (`orphan`, `broken-link`, `contradiction`, `staleness`, `tag`, `page-size`,
   `sha256-drift`, `log-rotation`) each have a tiny fixture library and a test
   whose name contains the check name. A new check comes with both. The docs
   say plainly what lint does not check (it checks form, not truth); keep that
   list true when you change a check.
6. **The example is invented and passes; the scaffold passes.** The example
   library must lint clean, and a freshly scaffolded library must lint clean.
   No page, name or number in the example comes from a real library.
7. **Everything is a proposal.** Every name, kind, tag, threshold and number in
   the docs and skills is labelled as a changeable default. The conversation
   before an ingest is a recommended default, not something a tool enforces.
   Do not claim a measured benefit: the project has none (see
   `docs/ADOPTION.md` C7).
8. **Generic words only.** Say keeper, human, library and reader. Do not
   describe any particular setup, persona or real library.
9. **No private data in the repo.** No personal names, home paths, hostnames,
   addresses, chat ids, bot handles, model assignments, ports of a private
   service or tokens. Examples use obvious fakes (`example.com`). Secrets never
   appear in a doc, a test or a commit message.
10. **Say what is tested, and cite what you claim.** Only Hermes is tested.
    Every user-facing document says "tested on Hermes only; other targets follow
    the vendors' documented conventions and are untested", on one line. Every
    outside claim in `docs/GROUNDS.md` has a URL, an access date and a quote that
    exists on the page, or is marked as a paraphrase; whether the stock
    `llm-wiki` skill ships with Hermes is reported there as not settled, and
    must stay so until it is. Check each quote against the page itself and never
    edit a quote to make it fit. `scripts/check.sh` fails if a document lacks the
    sentence or links to a file that does not exist.
11. **Never write in a doc what did not happen.** Output shown in a doc was
    produced by running the command; if you change a tool, a fixture or the
    example, run it again and quote what it prints. A snippet you did not run is
    labelled untested.
12. **The hook reads Hermes's real payload.** Hermes puts the event fields of a
    shell hook under `extra`; the hook accepts that shape and, as a fallback, a
    flat one. Keep both covered by tests, and keep the hook fail-open: when the
    server is down, slow or has nothing to say, it prints nothing and exits 0.
    Because a fail-open hook fails silently, never claim in a doc that it works
    without a check that shows it firing.
13. **Skills cannot be gated on provider or model.** Each skill states its
    trigger in plain words and its description stays within 60 characters in the
    form "Use when ...". The skills are text: they give a model a procedure and
    do not enforce it.
14. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
```

runs, in order: the unit tests of the tools, the installer, the scanner and the
server's core, command line and hook; the server's own tests, only where `mcp`
is importable; shell assertions on exit codes; the example and scaffold lint;
an import check that only standard-library modules (and this project's own)
appear at the top of any file; the privacy scan; an installer round trip on a
scratch folder (dry run writes nothing, install, uninstall leaves nothing); the
documentation check (relative links resolve, every document carries the
tested-on sentence); and the live smoke test of the server, only where `mcp`
is importable and the port is free. To run one suite:

```
python3 -I -B -m unittest discover -s tools/library/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the
gate scans this project's files only, never the outer repository's history. The
scanner holds no word list: the maintainer keeps a private terms file (one term
per line) outside this repository and never stores it here. Run:

```
LB_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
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
- Link to the official Hermes pages and the idea file. Do not restate their
  details here beyond a short summary.
- Commits are small, with conventional messages (`feat(lint): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version.
- Keep `docs/ADOPTION.md`, `docs/METHOD.md` and the tools in step. If a check,
  an exit code, an output shape or a default changes, update the guides, the
  skills, the example and the tests together.
