# Notice

it-team is released under the MIT licence (see `LICENSE`).

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## Where the pieces come from

- **The proposal.** A method for running a small team of agent profiles over a self-hosted lab, with a human who approves, is described here from first principles, in this project's own words. It is written fresh from the method and from the vendors' public documentation; no text from any private setup, skill or runbook is copied.
- **The checker** (`plancheck.py`) is written for this project. It reads files and checks their shape; it contacts nothing.
- **The installer, the privacy scanner and the check script** are adapted in layout and convention from earlier projects in the same toolkit by the same maintainer (`AI/hermes-agent-toolkit/`), released under the MIT licence; the code is this project's own.
- **The worked example and the templates** are invented: every host, address and name in them is fictional (documentation address range, `example.com`).

## Names and trademarks

Hermes, Proxmox, OPNsense, AdGuard Home, Nginx Proxy Manager, Twingate, TrueNAS, Docker, Home Assistant and Ubuntu are named only as examples of products a lab may run. Each belongs to its own owner. This project is not affiliated with, endorsed by or derived from any of them, and does not change or redistribute them.

## Third-party code

None is bundled. Everything uses the Python standard library only.

## Contributing

Anyone who contributes text or code must be able to say they wrote it or have the right to share it under the MIT licence.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.
