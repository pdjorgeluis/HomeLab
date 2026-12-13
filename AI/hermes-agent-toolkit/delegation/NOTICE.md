# Notice

delegation is released under the MIT licence (see `LICENSE`).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Where the pieces come from

- **The installer, the privacy scanner, the check script and the shape of the documentation** are adapted from two earlier projects in the same toolkit by the same maintainer, `change-protocol` and `request-budget` (`AI/hermes-agent-toolkit/`), both released under the MIT licence. They were adapted, not copied unchanged: the checker here tests the shape of card and gate files; the installer installs three skills with a per-skill name fallback and its own uninstall rules; the scanner holds no word list and reads one from a file kept outside the project.
- **The method** (three layers; a self-contained card with acceptance commands and expected output; an Execution line set by the coordinator and final for the lead; independent verification; chained cards; a gate with a capped fix loop) is restated here from first principles, in this project's own words. Claims that rest on other people's published pages are listed in `docs/GROUNDS.md`, each with its page, the access date (2026-12-13) and the sentence relied on. Those sentences are quoted in short fragments for attribution and remain the property of their publishers. No text from another project's documents or skills is included.
- **The three skills, the worked examples (which are invented) and the documentation** were written for this project.

## Names and trademarks

Hermes, Anthropic, Claude, Claude Code, Codex and OpenCode are named only to say where files go or what a source page covers. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from any of them. It describes a way of using the Hermes task board; it does not change or redistribute Hermes.

## Third-party code

None. The checker, the installer and the scanner use only the Python standard library, and nothing is bundled from other projects.

## Contributing

Anyone who contributes text must be able to say they wrote it or have the right to share it under the MIT licence.
