# Notice

library is released under the MIT licence (see `LICENSE`).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Where the pieces come from

- **The pattern.** Keeping a persistent, compiled wiki of markdown between you and your raw sources, with an index, a log and a schema file, comes from Andrej Karpathy's "LLM Wiki" idea file (a public gist) and from the `llm-wiki` skill that Hermes documents. This project builds on that pattern, names it and links to it; it is not affiliated with its author. The idea file's own words are quoted in short fragments in `docs/GROUNDS.md`, each with the page, the access date (2026-12-13) and the sentence relied on. Those fragments remain the property of their authors and publishers.
- **The method's additions** (one live home for every fact, an untrusted and hash-stamped raw layer, conventions that a tool checks, an audit lane, a tangent ledger, a contradiction policy, the tiering recommendation) are restated here from first principles, in this project's own words. They come from the maintainer's own use of such a library. No text from another project's documents or skills is included.
- **The tools** (`ingest.py`, `lint.py`, `init.py`, `libserver/`) are a clean, public rewrite of the maintainer's own earlier working tools, with every private name, path and default removed. They are not the earlier tools themselves, and they do not import them. Behaviour that differs from the earlier tools is deliberate (for example, lint fixes nothing unless you pass `--fix`).
- **The installer, the privacy scanner, the check script and the shape of the documentation** are adapted from three earlier projects in the same toolkit by the same maintainer, `change-protocol`, `request-budget` and `delegation` (`AI/hermes-agent-toolkit/`), all released under the MIT licence.
- **The three skills, the templates, the example library (invented) and the documentation** were written for this project.

## Names and trademarks

Hermes, Anthropic, Claude, Claude Code, Codex, OpenCode, Obsidian and the Model Context Protocol are named only to say where files go or what a source page covers. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from any of them. It describes a way of keeping a library with Hermes; it does not change or redistribute Hermes.

## Third-party code

None is bundled. The ingest tool, the lint tool, the scaffold, the command line, the installer and the scanner use only the Python standard library. The optional server imports the third-party packages `mcp` and `starlette` (the second comes with the first) if you have installed them yourself; this project does not include, vendor or redistribute them, and they remain under their own licences.

## Contributing

Anyone who contributes text or code must be able to say they wrote it or have the right to share it under the MIT licence.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
