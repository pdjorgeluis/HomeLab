# skill-craft

A short proposal for keeping a folder of Hermes skills tidy: a few documents, and one small read-only script that reports shape problems in a folder of skills. The documents point to the official guidance first and add only five small habits from one setup.

**Abstract.** This page offers an option, not an answer. It holds documents that send you to the official Hermes and Agent Skills pages first and say plainly that this page adds little to them, five small habits that one setup uses, and `skillcheck.py`, a single Python file that reads a whole folder of skills at any time and prints what does not match a few shape rules. The script edits nothing, runs nothing it finds and uses no network. Nothing here has been measured, and the page says so wherever a habit is described.

This page is a proposal, not a definitive way to manage skills. No measurement shows that these habits improve a skill library.

As of 2026-12-14. The Hermes version read for this page is v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Words used here. A **skill** is a folder that holds a file named `SKILL.md` [docs: DOC32]. The **frontmatter** is the block of settings at the top of that file. The **stock linter** is the advisory check that Hermes runs when an agent writes a skill [docs: DOC7]. An **adopter** is anyone, a person or an agent, deciding whether to use this page. The **operator** is the person who owns the skills folder and decides.

## Read the official pages first

These four pages are the source of every figure on this page. Read them before anything else here. The quotes and the date each was read are in [docs/GROUNDS.md](docs/GROUNDS.md).

- Hermes, the skills page: <https://hermes-agent.nousresearch.com/docs/user-guide/features/skills>
- Hermes, the creating-skills page: <https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills>
- The open Agent Skills standard, the specification: <https://agentskills.io/specification>
- The open Agent Skills standard, the guidance for skill creators: <https://agentskills.io/skill-creation/best-practices>

## Start here

If you are deciding whether to use this page, read [docs/ADOPTION.md](docs/ADOPTION.md) first. Its first section says what the official guidance already gives you, and its title says the honest answer for many libraries: maybe not. Nothing on this page asks you to install, create, change or delete anything.

## What this page is

- **Documents.** A fit guide, five small habits, an exact description of the script, the sources of every statement, and a privacy note. The table below lists them.
- **One read-only script.** `tools/skill-craft/skillcheck.py` reads a folder of skills and prints one line per finding. You copy that one file and run it; there is nothing to install. With a second mode it checks that, when you split one skill into several, no line of the original has been lost.
- **The rules.** Nine rules for the shape of a skill folder, and one for a split. The numeric limits default to the official figures; every stricter setting is a convention of this page or of one setup and is off until you switch it on. [docs/CHECKER.md](docs/CHECKER.md) states each one exactly.

## What this page is not

- It is not a Hermes feature, not an official tool and not affiliated with the Hermes project or the open standard.
- It is not offered as a replacement for the stock linter or for any official validator. The stock linter runs when an agent writes a skill [docs: DOC7]; the script runs over a whole folder at any time. They look at different things.
- It does not judge whether a skill is good. It reads shape, never meaning.
- It has no installer and no skills. There is nothing to add to your Hermes install.
- It is not the only way, and it is not shown to help. There is no measurement behind any habit or rule here.

## Requirements

Python 3.10 or newer, and nothing else: the script uses only the Python standard library. Commands on this page start with `python3 -I -B`, which runs Python in isolated mode and writes no bytecode.

## The documents

| Document | What it is for |
|----------|----------------|
| [docs/ADOPTION.md](docs/ADOPTION.md) | Should you adopt this? The official guidance first, who might want the rest and who should not, alternatives, costs, a minimal first step, limits, and a read-only decision table |
| [docs/PRACTICES.md](docs/PRACTICES.md) | Five small habits from one setup, each with its alternative and its plain "no evidence it helps" |
| [docs/CHECKER.md](docs/CHECKER.md) | Every flag, rule and exit code of `skillcheck.py`, the parser's limits, known false positives, how to add a rule |
| [docs/GROUNDS.md](docs/GROUNDS.md) | Quotes from the official pages, the exact help text used, the one-setup facts, and the grounding of each rule |
| [docs/PRIVACY.md](docs/PRIVACY.md) | What the script reads, prints, writes and sends (nothing leaves the machine) |
| [NOTICE.md](NOTICE.md) | Clean-room statement, names and trademarks |
| [CHANGELOG.md](CHANGELOG.md) | Releases of this page |

## A first look, in one command

Run the script on a folder of invented skills that ships with this page. This is the real output, with the summary line on standard error:

```
python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/clean
skillcheck: 2 skills, 0 errors, 0 warnings
```

On your own skills, work on a copy, as [docs/ADOPTION.md](docs/ADOPTION.md) describes.

## Where each statement about Hermes comes from

Every sentence about what Hermes does carries a tag. `[docs: ID]` points to a word-for-word quote in [docs/GROUNDS.md](docs/GROUNDS.md), with its page address and the access date 2026-12-14. `[help: ID]` points to the exact text printed by a Hermes `--help` or `--version` command. `[convention]` marks a choice of this page or of one setup. `[observed]` marks something seen in one setup, which a reader cannot check from outside. This page does not say that the documentation lacks anything, because the whole documentation set was not searched.

## Checking this page

Run `bash scripts/check.sh` from this folder. It runs the page's own unit tests, a smoke run of the script over each fixture, and checks that every document carries the tested-on sentences on one line, that every relative link resolves, that every Hermes command written in a code span sits on a line with a source tag, and that no secret-shaped text, email address, private address or home path is present. The last line is `ALL CHECKS PASSED` when everything holds. With `SC_STRICT=1` it also demands the complete file set. The privacy scan reads an optional private word list from the file named by the `SC_TERMS_FILE` variable; the page ships no such list.

## Licence

MIT, see [LICENSE](LICENSE). For clean-room and trademark statements see [NOTICE.md](NOTICE.md).

Contributor and agent instructions: [AGENTS.md](AGENTS.md).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
