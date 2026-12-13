# AGENTS.md — working on mcp-stack

Instructions for AI agents and people who change this repository. (To *install*
the skills, see `docs/AGENT-INSTALL.md` instead. To *decide whether per-profile
MCP provisioning suits you*, see `docs/ADOPTION.md`.)

**Abstract.** This repo holds a proposal for choosing, provisioning, auditing and
costing MCP servers across several Hermes agent profiles, with the evidence we
measured, a read-only audit tool, a tool-size measuring tool, two installable
skills, templates and an invented worked example. Everything is pure Python
standard library and Markdown except that one server's size tool needs the third
party `mcp` client. Keep it that way: hermetic tests, no private data, tools
that act only where they say they act. Run `bash scripts/check.sh` before every
commit; it must print `ALL CHECKS PASSED`.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Layout

- `tools/mcp-stack/mcpmatrix.py` builds a profile-by-server audit matrix by
  running the documented `hermes` command-line output (no YAML parsing, no
  third-party dependency).
- `tools/mcp-stack/mcpsize.py` measures one server's tool-list size (characters,
  words, estimated tokens), needing the third-party `mcp` client, imported lazily
  inside a function.
- `tools/mcp-stack/skills/<name>/SKILL.md` the two skills: `mcp-fit` (a read-only
  assessment) and `mcp-provision` (a provisioning procedure).
- `tools/mcp-stack/templates/` the provisioning table and decision table
  templates; `tools/mcp-stack/example/` an invented matrix and table.
- `tools/mcp-stack/tests/` unit tests; `fixtures/` holds an invented `hermes`
  stub and expected outputs.
- `data/` raw measurement files behind `docs/MEASUREMENTS.md`; scrubbed before
  publication (no profile names, session ids or home paths; public server names
  and tool counts only, dated).
- `install.py` installer for the two skills only (a per-skill `-alt` fallback
  name on a name collision, a manifest, dry run, uninstall).
- `scripts/check.sh` runs every check; `scripts/privacy-scan.py` is the privacy
  gate.
- `docs/` guides: `ADOPTION.md` (fit), `METHOD.md`, `OPERATIONS.md`,
  `MEASUREMENTS.md` (context-cost measurements), `GROUNDS.md` (every outside
  claim and every command statement with its source), `INSTALL.md`,
  `AGENT-INSTALL.md`, `PRIVACY.md`, `TARGETS.md` (what is verified per target).

## Rules

1. **Python 3.10+ standard library only, with one exception.** `mcpsize.py`
   needs the third-party `mcp` client package, imported lazily inside a
   function; nothing else may import it, and its tests are skipped with a clear
   message when the package is missing. Windows is unsupported and documented as
   such.
2. **Every Python call is `python3 -I -B`** in scripts, tests and docs: `-I`
   isolates the run from the environment and the current directory, and `-B`
   stops bytecode files from appearing in the tree.
3. **Tests are hermetic.** `unittest` only. No network, and no reads or writes
   of the real home directory: set `HOME` and the `XDG_*` variables to a temp
   folder. The tool-size tool's server tests start an invented local MCP server
   inside a temp directory only when `mcp` is importable; otherwise they skip.
   The one exemption for the real environment is a terms file named by
   `MS_TERMS_FILE`.
4. **`mcpmatrix.py` runs only documented commands.** It parses `hermes profile
   list` and `hermes -p P mcp list` as text, pinned to the tested Hermes
   version. It fails loudly (nonzero exit, clear message) on a line it cannot
   parse; it never skips silently. `--count-tools` additionally runs
   `hermes -p P mcp test <server>` once per distinct server, which spawns
   servers and may use the network; it is off by default and never run by tests.
5. **The tools act only where they say.** `mcpmatrix.py` changes nothing and
   prints no environment value and no header. `mcpsize.py` connects only to the
   server named on its command line. The installer touches skills only and
   never edits a configuration file, a service or a hook.
6. **No profile names, no keys.** No profile names from the source setup
   anywhere in the repo; test fixtures use invented names only. No tokens,
   keys, headers or environment values printed or saved; a secret planted in
   the environment by a test is cleared from output.
7. **Everything is a proposal.** Every name, number, threshold and default is a
   changeable default; no measured benefit is claimed (see `docs/ADOPTION.md`
   C7); `mcpmatrix.py`'s findings end in "(a count, not a verdict)".
8. **Say what is measured, and cite what you claim.** Only Hermes is tested.
   Every user-facing document says "tested on Hermes only; other targets follow
   the vendors' documented conventions and are untested", on one line. Every
   outside claim in `docs/GROUNDS.md` has a URL, an access date and a quote that
   exists on the page, or is marked as a paraphrase; M2 rows cite source file
   and function as "source, v0.22.6" and are marked measured or inferred.
   Check each quote against the page itself and never edit a quote to make it
   fit. `scripts/check.sh` fails if a document lacks the sentence or links to a
   file that does not exist.
9. **Never write what did not happen.** Output shown in a doc was produced by
   running the command; every figure in `docs/ADOPTION.md` C2 and
   `docs/MEASUREMENTS.md` equals `data/m1_tools.json` exactly. A snippet you did
   not run is labelled untested.
10. **Skills cannot be gated on provider or model.** Each skill states its
    trigger in plain words and its description stays within 60 characters in the
    form "Use when ...". The skills are text: they give a model a procedure and
    do not enforce it.
11. **Do not publish.** No remote, no push, no tag and no release unless the
    maintainer says so.

## Checks

```
bash scripts/check.sh
```

runs, in order: the unit tests (the server-size tests are skipped with a message
when `mcp` is absent); shell assertions on exit codes; the matrix on the invented
stub compared line for line with stored expected output; the example; an import
check that only standard-library modules (and this project's own modules) appear
at the top of any file; the privacy scan; an installer round trip on a scratch
folder (dry run writes nothing, install, uninstall leaves nothing); and the
documentation check (relative links resolve, every document carries the
tested-on sentence). To run one suite:

```
python3 -I -B -m unittest discover -s tools/mcp-stack/tests -t .
```

**Privacy gate.** When this folder sits inside a larger git repository, the
gate scans this project's files only, never the outer repository's history. The
scanner holds no word list: the maintainer keeps a private terms file (one term
per line) outside this repository and never stores it here. Run:

```
MS_TERMS_FILE=/path/to/terms.txt bash scripts/check.sh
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
- Link to the official Hermes pages for MCP servers and `hermes mcp`. Do not
  restate their flags or behaviour here.
- Commits are small, with conventional messages (`feat(audit): ...`,
  `docs: ...`, `fix(install): ...`). One change per commit.
- This repository's own `CHANGELOG.md` records releases of the project, by
  version.
- Keep `docs/ADOPTION.md`, `docs/MEASUREMENTS.md` and `data/m1_tools.json` in
  step: if a figure changes, the data file and the docs tables change together.
