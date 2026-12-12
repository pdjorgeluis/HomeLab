# Notice

request-budget is released under the MIT licence (see `LICENSE`).

Tested on Hermes only; other targets follow vendors' documented conventions and are untested.

## Where the pieces come from

- **The measuring tool, the installer, the privacy scanner and the shape of the documentation** are adapted from the change-protocol method in this same toolkit (`AI/hermes-agent-toolkit/change-protocol/`), an earlier project by the same maintainer, also released under the MIT licence. They were adapted, not copied unchanged: the tool measures API-call logs instead of checking changelog shape, the installer installs three skills with a name fallback, and the scanner's terms file stays outside the repository.
- **The method** (few round-trips, small output, a stable start of the conversation, one session per task, measure before you claim) is restated here from first principles, in this project's own words. Claims that rest on Anthropic's published documentation are listed in `docs/WORKFLOW.md` under Grounds, each with its page and the sentence relied on; the pages are quoted in short fragments for attribution and are the property of their publisher. No text from another project's documents or skills is included.
- **The three skills, the worked example and the documentation** were written for this project.

## Names and trademarks

Hermes, Claude, Claude Code, Anthropic, Codex and OpenCode are named only to say where files go or what a source page covers. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from any of them.

## Third-party code

None. The tool, the installer and the scanner use only the Python standard library, and nothing is bundled from other projects.

## Contributing

Anyone who contributes text must be able to say they wrote it or have the right to share it under the MIT licence.
