# plugin-rehearsal

A short proposal, in documents only, for trying a Hermes plugin on a throwaway copy of a profile before installing it into a profile in daily use. The documents point to the official Hermes pages first, say plainly that this page adds little to them, and then describe eight optional steps that one setup uses, each with an alternative and each with the words "no evidence it helps".

**Abstract.** This page records one setup's habit and offers it as an option, not an answer. It holds a fit guide that begins with what the official pages already give you and ends with a decision table of commands that only read, a description of eight optional steps, a short list of single observations from that one setup, the sources of every statement about Hermes, and a privacy note. It has no tool, no installer and no skills of its own. Nothing here has been measured, and for most plugins installing directly is a reasonable alternative.

This page is a proposal, not a definitive way to try a plugin. No measurement shows that rehearsing a plugin on a clone makes adopting it safer.

As of 2026-12-14. The Hermes version read for this page is v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.

Words used here. A **plugin** is a folder of code, with a manifest file, that adds tools or hooks to Hermes [docs: DOC20]. A **profile** is a separate Hermes home directory [docs: DOC26]; the current documentation calls it an agent, while the commands still say profile [docs: DOC27], and this page uses the word of the commands. A **clone** is a new profile made from an existing one with the clone options of `hermes profile create` [help: HLP2]. The **source profile** is the one that is cloned, and the **live profile** is the one in daily use; they are often the same. A **rehearsal** is this page's own word for trying a plugin on a clone first; it is not an official term [convention]. The **operator** is the person who owns the profiles and decides. An **agent** is an AI assistant that may be reading this page for the operator.

## Read the official pages first

These pages are the source of every statement about Hermes on this page. Read them before anything else here. The quotes and the date each page was read are in [docs/GROUNDS.md](docs/GROUNDS.md).

- Hermes, the plugins page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/plugins>
- Hermes, the plugin catalog page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/plugin-catalog>
- Hermes, the profiles page: <https://hermes-agent.nousresearch.com/docs/user-guide/profiles>
- Hermes, the sessions page: <https://hermes-agent.nousresearch.com/docs/user-guide/sessions>

The installed program also explains itself. The text printed by a `--help` or `--version` command on your own install is the first thing to read, and the exact text printed on v0.22.6 is quoted in [docs/GROUNDS.md](docs/GROUNDS.md).

## Start here

If you are deciding whether to use this page, read [docs/ADOPTION.md](docs/ADOPTION.md) first. Its first section says what the official pages already give you, and its title gives the honest answer for many readers: maybe not. Nothing on this page asks you to install, create, change or delete anything, and no command on this page was run to write it, apart from `--help` and `--version` commands.

## What this page is

- **Documents only.** A fit guide, eight optional steps, single observations, the sources, and a privacy note. The table below lists them.
- **About plugins.** The subject is trying one plugin on a clone of a profile. By extension it covers a change to a toolset, a skill or a workflow, and no more; [docs/METHOD.md](docs/METHOD.md) says so in one short paragraph.
- **One setup's habit.** Every step is a choice made in one setup, with its alternative named. No step is shown to help.

## What this page is not

- It is not a Hermes feature, not an official procedure, and not affiliated with the Hermes project.
- It is not about updating Hermes itself. It does not describe a version update of any kind.
- It is not shown to lower the risk of adopting a plugin. On the default terminal backend a profile has the same filesystem access as your user account [docs: DOC38], host profiles share user-level command-line state by default [docs: DOC39], and plugin Python dependencies live in "the shared environment" [docs: DOC30]; [docs/ADOPTION.md](docs/ADOPTION.md) states this with its sources.
- It has no tool, installer, skill or checker for readers. The scripts in `scripts/` check this page's own documents and are described below.
- It is not the only way. Installing a plugin directly, and removing it again if it disappoints, is an ordinary alternative that [docs/ADOPTION.md](docs/ADOPTION.md) names.

## Requirements

Hermes, and nothing else, to read the documents. The commands shown in the documents are shown and not run: each is marked unrun, except `--help` and `--version` lines. To run this page's own check script you also need `bash` and Python 3.10 or newer, with the standard library only.

## The documents

| Document | What it is for |
|----------|----------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | Should you adopt this? The official pages first, who might want a rehearsal and who should not, alternatives, costs, a minimal first step, limits, and a decision table of commands that only read |
| [docs/METHOD.md](docs/METHOD.md) | Eight optional steps from one setup, each with its alternative, how to try it (unrun commands) and a plain "no evidence it helps"; a short paragraph on plugins that need their own server, marked out of scope; a short paragraph on extension |
| [docs/PITFALLS.md](docs/PITFALLS.md) | Single observations from one setup, each labelled, with what a reader could check alone |
| [docs/GROUNDS.md](docs/GROUNDS.md) | Quotes from the official pages, the exact help text used, the observations, and the grounding of each step |
| [docs/PRIVACY.md](docs/PRIVACY.md) | What a clone copies, what the steps write and where, what a session export may contain, and what to keep private |
| [NOTICE.md](NOTICE.md) | Clean-room statement, names and trademarks |
| [CHANGELOG.md](CHANGELOG.md) | Releases of this page |

## Where each statement about Hermes comes from

Every sentence about what Hermes does carries a tag. `[docs: ID]` points to a word-for-word quote in [docs/GROUNDS.md](docs/GROUNDS.md), with its page address and the access date 2026-12-14. `[help: ID]` points to the exact text printed by a Hermes `--help` or `--version` command. `[convention]` marks a choice of this page or of one setup. `[observed]` marks something seen in one setup that a reader cannot check from outside. This page does not say that the official documentation lacks anything, because the whole documentation set was not searched.

## Checking this page

Run `bash scripts/check.sh` from this folder. It runs the unit tests of the checks, then checks that every document carries the tested-on sentence on one line, that every relative link resolves, that every code span that starts with the Hermes command name sits on a line with a source tag, that no fenced block that deletes a profile lacks a warning line above it or carries a confirmation-skipping flag, that the tags name defined sources, that no secret-shaped text, email address, private address or home path is present, and that no stray file is in the tree. The last line is `ALL CHECKS PASSED` when everything holds. With `PR_STRICT=1` it also demands the complete file set. The privacy scan reads an optional private word list from the file named by the `PR_TERMS_FILE` variable; this page ships no such list.

## Licence

MIT, see [LICENSE](LICENSE). For clean-room and trademark statements see [NOTICE.md](NOTICE.md).

Contributor and agent instructions: [AGENTS.md](AGENTS.md).

Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
