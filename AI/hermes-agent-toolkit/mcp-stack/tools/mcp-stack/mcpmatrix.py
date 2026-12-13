#!/usr/bin/env python3
"""mcpmatrix.py - read-only audit: which MCP servers are on or off in which Hermes profile.

    python3 mcpmatrix.py [--profiles P1,P2,...] [--hermes PATH] [--count-tools]

For each profile it runs `hermes -p P mcp list` and parses the table the command prints
(name, transport, tools column, enabled or disabled). It prints a matrix with one row per
profile and one column per server (`on`, `off`, or `-` when the profile does not have the
server), then findings, one per line, each starting `FINDING <kind>:`:

    same-on-everywhere  a server that is enabled in every profile (needs two or more profiles)
    unused              a server that is configured and off in every profile that has it
    heavy-on-narrow     per profile, the number of enabled servers: a count, never a verdict

The last line is `RESULT: OK` (exit 0) or `RESULT: UNPARSED <n> line(s)` (exit 1; the line
numbers are named, nothing is skipped silently). `hermes` missing or a usage error: exit 2.
Any other failure of `hermes` itself prints `RESULT: ERROR ...` and exits 1.

With `--count-tools` it also runs `hermes -p P mcp test <server>` once per distinct server to
count tools. That starts the servers and may use the network, so it is off by default.

The tool changes nothing. It prints no environment value, no transport text (a URL can carry a
secret) and no HTTP header. It reads `hermes --version`, prints the version, and warns (never
fails) when it is not the version the parser was written against. Stdlib only.
"""

import argparse
import re
import subprocess
import sys

TESTED_VERSION = "0.22.6"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]*$")
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

ROW_RE = re.compile(
    r"^\s+(?P<name>\S+)\s+(?P<transport>.+?)\s+(?P<tools>all|\d+ selected|-\d+ excluded)\s+"
    r"(?P<status>\u2713 enabled|\u2717 disabled)\s*$")
HEADER_RE = re.compile(r"^\s*Name\s+Transport\s+Tools\s+Status\s*$")
TITLE_RE = re.compile(r"^\s*MCP Servers:\s*$")
RULE_RE = re.compile(r"^[\s\u2500]*\u2500[\s\u2500]*$")
EMPTY_RE = re.compile(r"^\s*(No MCP servers configured\.|Add one with:|hermes mcp add .*)\s*$")

PROFILE_HEADER_RE = re.compile(r"^\s*Profile\s+Model\s+Gateway\s+Alias\s+Distribution\s*$")
PROFILE_ROW_RE = re.compile(
    r"^(?: \u25c6|  )(?P<name>\S+)(?P<default> \(default\))?\s+\S+\s+(?:running|stopped)\s+\S+\s+\S.*$")
VERSION_RE = re.compile(r"\bv(\d+(?:\.\d+)+)")
TOOLS_RE = re.compile(r"Tools discovered:\s*(\d+)")


class HermesNotFound(Exception):
    pass


def strip_ansi(text):
    return ANSI_RE.sub("", text)


def parse_version(text):
    m = VERSION_RE.search(strip_ansi(text))
    return m.group(1) if m else None


def parse_mcp_list(text):
    """Return (servers, bad_line_numbers); servers is a list of (name, transport_kind, tools, enabled)."""
    servers, bad = [], []
    for n, raw in enumerate(strip_ansi(text).splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or TITLE_RE.match(line) or HEADER_RE.match(line) \
                or RULE_RE.match(line) or EMPTY_RE.match(line):
            continue
        m = ROW_RE.match(line)
        if not m:
            bad.append(n)
            continue
        transport = m.group("transport")
        kind = "http" if re.match(r"https?://", transport) else "stdio"
        servers.append((m.group("name"), kind, m.group("tools"), m.group("status").endswith("enabled")))
    return servers, bad


def parse_profile_list(text):
    """Return (profile_names, bad_line_numbers). A label ending `(default)` is the profile `default`."""
    names, bad, seen_rule = [], [], False
    for n, raw in enumerate(strip_ansi(text).splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or PROFILE_HEADER_RE.match(line):
            continue
        if RULE_RE.match(line):
            seen_rule = True
            continue
        m = PROFILE_ROW_RE.match(line) if seen_rule else None
        if not m:
            bad.append(n)
            continue
        names.append("default" if m.group("default") else m.group("name"))
    return names, bad


def run_hermes(exe, args, timeout):
    try:
        p = subprocess.run([exe, *args], capture_output=True, timeout=timeout)
    except (FileNotFoundError, PermissionError, NotADirectoryError) as exc:
        raise HermesNotFound(f"cannot run {exe!r}: {exc.strerror}")
    except subprocess.TimeoutExpired:
        return 124, "", "timed out"
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def build_matrix(profiles, per_profile):
    """per_profile: {profile: [(server, kind, tools, enabled)]}. Return (servers, rows)."""
    servers = []
    for p in profiles:
        for name, _k, _t, _e in per_profile[p]:
            if name not in servers:
                servers.append(name)
    rows = []
    for p in profiles:
        state = {name: ("on" if en else "off") for name, _k, _t, en in per_profile[p]}
        rows.append([p] + [state.get(s, "-") for s in servers])
    return servers, rows


def render_table(header, rows):
    table = [header] + rows
    widths = [max(len(r[i]) for r in table) for i in range(len(header))]
    return [("  ".join(c.ljust(w) for c, w in zip(r, widths))).rstrip() for r in table]


def findings(profiles, servers, rows):
    out = []
    cells = {s: [r[i + 1] for r in rows] for i, s in enumerate(servers)}
    if len(profiles) >= 2:
        for s in servers:
            if all(c == "on" for c in cells[s]):
                out.append(f"FINDING same-on-everywhere: {s}")
    for s in servers:
        if "on" not in cells[s]:
            out.append(f"FINDING unused: {s}")
    for r in rows:
        n = sum(1 for c in r[1:] if c == "on")
        out.append(f"FINDING heavy-on-narrow: {r[0]}: {n} enabled server(s) (a count, not a verdict)")
    return out


def count_tools(exe, profiles, per_profile):
    """One `mcp test` per distinct server, run in the first profile that has it. Returns lines."""
    lines, done = [], set()
    for p in profiles:
        for name, _k, _t, _e in per_profile[p]:
            if name in done:
                continue
            done.add(name)
            if not NAME_RE.match(name):
                lines.append(f"TOOLS {name}: not counted (unusual server name)")
                continue
            rc, out, _err = run_hermes(exe, ["-p", p, "mcp", "test", name], 120)
            m = TOOLS_RE.search(strip_ansi(out))
            lines.append(f"TOOLS {name}: {m.group(1)}" if m and rc == 0
                         else f"TOOLS {name}: not counted (hermes mcp test exited {rc})")
    return lines


def build_parser():
    ap = argparse.ArgumentParser(
        prog="mcpmatrix.py",
        description="Read-only matrix of Hermes profiles by MCP servers (on, off, or - when absent).")
    ap.add_argument("--profiles", metavar="P1,P2,...",
                    help="profile names to audit (default: read from `hermes profile list`)")
    ap.add_argument("--hermes", metavar="PATH", default="hermes", help="the hermes executable (default: hermes)")
    ap.add_argument("--count-tools", action="store_true",
                    help="also run `hermes mcp test` once per distinct server to count tools "
                         "(starts the servers; may use the network)")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    exe = args.hermes
    unparsed = []     # (label, line number)
    failures = []     # profiles for which hermes failed
    try:
        rc, out, _err = run_hermes(exe, ["--version"], 60)
        version = parse_version(out) if rc == 0 else None
        if version is None:
            version_line = f"hermes version: unknown (tested: {TESTED_VERSION})"
        else:
            version_line = f"hermes version: {version} (tested: {TESTED_VERSION})"
        if args.profiles is not None:
            profiles = [p.strip() for p in args.profiles.split(",") if p.strip()]
            if not profiles or not all(NAME_RE.match(p) for p in profiles):
                print("mcpmatrix: --profiles needs comma-separated names of letters, digits, '_', '.', '-'",
                      file=sys.stderr)
                return 2
        else:
            rc, out, _err = run_hermes(exe, ["profile", "list"], 60)
            if rc != 0:
                print(f"{version_line}\nRESULT: ERROR `hermes profile list` exited {rc}")
                return 1
            profiles, bad = parse_profile_list(out)
            unparsed += [("profile-list", n) for n in bad]
        per_profile = {}
        for p in profiles:
            rc, out, _err = run_hermes(exe, ["-p", p, "mcp", "list"], 60)
            if rc != 0:
                failures.append(p)
                per_profile[p] = []
                continue
            servers, bad = parse_mcp_list(out)
            per_profile[p] = servers
            unparsed += [(p, n) for n in bad]
        tool_lines = count_tools(exe, profiles, per_profile) if args.count_tools else []
    except HermesNotFound as exc:
        print(f"mcpmatrix: hermes not found: {exc}", file=sys.stderr)
        return 2

    lines = [version_line]
    if version is not None and version != TESTED_VERSION:
        lines.append(f"WARNING: parser written against Hermes {TESTED_VERSION}, this is {version}; "
                     "check the matrix against `hermes mcp list` by hand")
    servers, rows = build_matrix(profiles, per_profile)
    lines.append(f"profiles: {len(profiles)}  servers: {len(servers)}")
    lines.append("")
    lines += render_table(["profile"] + servers, rows)
    if tool_lines:
        lines.append("")
        lines += tool_lines
    lines.append("")
    lines += findings(profiles, servers, rows)
    for label, n in unparsed:
        lines.append(f"UNPARSED {label} line {n}")
    for p in failures:
        lines.append(f"ERROR profile {p}: `hermes mcp list` failed")
    if unparsed:
        lines.append(f"RESULT: UNPARSED {len(unparsed)} line(s)")
    elif failures:
        lines.append(f"RESULT: ERROR hermes failed for {len(failures)} profile(s)")
    else:
        lines.append("RESULT: OK")
    print("\n".join(lines))
    return 1 if unparsed or failures else 0


if __name__ == "__main__":
    sys.exit(main())
