# Notice

code-team is released under the MIT licence (see `LICENSE`).

The licence text itself is the file named there.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Nothing below claims more than that.

## Where the pieces come from

- **The method.** A way of running software work through one orchestrator and three workers (scout, builder, verifier), with a human who ratifies, is described from first principles in this project's own words, from the vendors' public documentation. No text from any private setup, skill, soul or runbook is copied or was used as drafting input (a clean-room statement).
- **The checker** (`codecheck.py`) is written for this project. It reads files and checks their shape; it contacts nothing.
- **The installer, the privacy scanner and the check script** are adapted in layout and convention from earlier projects in the same toolkit by the same maintainer (`AI/hermes-agent-toolkit/`), released under the MIT licence; the code is this project's own.
- **The worked example and the templates** are invented: every repository, name, command and result in them is fictional.
- **The documents, the four role charters and the orchestrator skills** are written for this project from its specification, the checker's own behaviour and the vendors' public documentation. They are clean-room work: no text of any private skill, soul, charter or runbook was copied or used as drafting input.
- **Quotations.** `docs/GROUNDS.md` quotes short sentences from the Hermes documentation and from three other tools' documentation, each with its page address and access date, so that a reader can check a statement against its source. The quoted text belongs to its owners and is used only to say what the page says. The `--help` lines reproduced there are output of the installed Hermes command line.
- **Related pages.** `delegation`, `it-team`, `metis-momus`, `change-protocol` and `request-budget` are other pages of the same toolkit, named as related reading and linked or named only; none of their text is copied here, and this page requires none of them.

## Names and trademarks

Hermes and git are named only as the tools this page is tested with. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from either.

## Third-party code

None is bundled. Everything uses the Python standard library only.

## Contributing

Anyone who contributes text or code must be able to say they wrote it or have the right to share it under the MIT licence.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
