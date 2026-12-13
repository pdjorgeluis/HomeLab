# Notice

mcp-stack is released under the MIT licence (see `LICENSE`).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Where the pieces come from

- **The proposal.** Choosing, provisioning, auditing and costing MCP servers per agent profile, with measured context cost and a read-only audit, is described here from first principles, in this project's own words. No text from another project's documents or skills is included.
- **The tools** (`mcpmatrix.py`, `mcpsize.py`) are a clean, public rewrite. `mcpmatrix.py` parses the documented `hermes mcp list` output; `mcpsize.py` connects with the third-party `mcp` client package, which this project does not bundle, vendor or redistribute. They are not derived from any earlier tool, and they do not import any earlier tool.
- **The two skills** (`mcp-fit`, `mcp-provision`) and the templates were written for this project.
- **The installer, the privacy scanner, the check script and the shape of the documentation** are adapted from three earlier projects in the same toolkit by the same maintainer, `change-protocol`, `request-budget` and `delegation` (`AI/hermes-agent-toolkit/`), all released under the MIT licence; the words are this project's own.
- **The measurement data** under `data/` comes from the measurement card that preceded this one (Hermes v0.22.6, 2026-12-13, MCP client `mcp` 2.3.0); the files were scrubbed before publication (profile name, session ids, home-directory paths and the local server's key and port were removed or replaced; sizes, counts and public-server names are as measured).

## Names and trademarks

Hermes, Anthropic, Claude, Claude Code, Codex, OpenCode, Obsidian and the Model Context Protocol are named only to say where files go or what a source page covers. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from any of them. It describes a way of choosing and costing MCP servers with Hermes; it does not change or redistribute Hermes.

## Third-party code

None is bundled. The installer, the privacy scanner and the check script use only the Python standard library. `mcpsize.py` imports the third-party package `mcp` only inside the function that needs it, so `--help` and every other part of the project work without it; if you run `mcpsize.py` without `mcp` installed it prints a clear message and exits 2. `mcp` remains under its own licence.

## Contributing

Anyone who contributes text or code must be able to say they wrote it or have the right to share it under the MIT licence.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
