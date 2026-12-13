# Privacy

What the project reads, writes and sends, and how the scanner keeps private data out.

Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

As of 2026-12-13, checked against Hermes v0.22.6.

## What the tools read and write

- `mcpmatrix.py` runs `hermes --version`, `hermes profile list` and `hermes -p P mcp list` (and, with `--count-tools`, `hermes -p P mcp test <server>`). It reads only command output. It writes nothing. It prints no environment value, no transport text (a URL can carry a secret) and no HTTP header.
- `mcpsize.py` connects to one server you name (`--stdio` or `--http`) and lists its tools. It writes nothing. With `--header-env NAME` it reads an Authorization header value from the environment variable NAME; it lives in memory only and is never printed; no header and no URL query is echoed on failure.
- `install.py` reads only the skills in this folder and writes only skill files under the target's skills location. It never reads or edits `config.yaml`, any profile, services or hooks.
- `scripts/privacy-scan.py` reads every file under `--root` (the `.git` folder is skipped) and prints findings; it never echoes the matched text.
- `scripts/check.sh` runs the unit tests, the matrix comparison, the skills checks, the import check, the privacy scan, the documentation-links check and the installer round trip on a scratch prefix. It never touches your real home directory: `HOME` and the `XDG_*` variables point at temporary folders.

## What the project sends

Nothing to the network. The unit tests never use the network. `mcpsize.py` may reach the server you point it at (that is its job); everything else is local.

## The privacy scanner

`scripts/privacy-scan.py` fails when private data or secret-looking text is in this folder. Two checks:

1. Generic patterns that contain no names: private-key headers, `sk-` and GitHub-token prefixes, long tokens near a secret word, home-directory paths, email addresses, private IPv4 addresses, 8–10 digit ids. They always run.
2. Forbidden terms, one per line, case-insensitive, read from the file named by `--terms-file` or `$MS_TERMS_FILE`. The scanner holds no word list of its own: the term file is kept outside the project (for this project, `~/.hermes/private/mcp-terms.txt`).

Findings print as `file:line: kind` and never echo the matched text. Exit 0 clean, 1 findings, 2 usage error.

## What is scrubbed

The measurement files under `data/` were scrubbed before publication: the profile name was removed or replaced with `<profile>`, session ids with `<session>`, the provider plugin name with `<provider>`, home-directory paths were dropped, and the local read-only knowledge-base server's key and port were replaced with `local-knowledge-base` and `<port>`. Sizes, counts and the names of public servers are as measured.

## Secrets

Never commit tokens or keys. If a secret-shaped string appears in a file here, that is a finding: remove it, scrub it, and re-run the scanner before committing.
