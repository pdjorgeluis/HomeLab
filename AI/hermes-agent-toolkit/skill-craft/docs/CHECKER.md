# The checker: skillcheck.py

**Abstract.** `skillcheck.py` is one Python file that reads a folder of skills and prints one line for each shape problem it finds: a frontmatter that does not read, a name that does not match its folder, two skills with one name, a description over a limit, a named support file that does not exist, and a few conventions you can switch on. A second mode takes one skill and the parts it was split into, and reports every line of the original that is in none of the parts. It never edits, runs or fetches anything, and it cannot judge whether a skill is any good. This page states every flag, every rule and every known false positive exactly.

This page is a proposal, not a definitive way to manage skills. No measurement shows that these habits improve a skill library.

As of 2026-12-14, checked against Hermes v0.22.6.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

Words used here. A **skill** is a folder that holds a file named `SKILL.md` [docs: DOC32]. The **frontmatter** is the block of settings at the top of that file, between two lines of three dashes. The **body** is everything after it. **Standard output** and **standard error** are the two text streams a command writes to; in a terminal both appear on screen. The **stock linter** is the advisory check Hermes runs when an agent writes a skill [docs: DOC7].

## 1. What it is, and what it is not

- It reads files. It opens them for reading and writes only to standard output and standard error.
- It never executes the content of a skill, never edits or fixes anything, never reaches the network, and imports only the Python standard library.
- It judges shape, never meaning or quality. A skill that passes every rule may still be a poor skill, and a skill that fails one may be fine.
- The stock linter runs when an agent writes a skill [docs: DOC7]. The checker runs over a whole folder at any time you choose, including skills written by hand. It is not offered as a replacement for the stock linter or for any official validator. The open standard names a reference validator on its specification page [docs: DOC23]; this page did not run it and does not compare the two.
- It needs Python 3.10 or newer. It was run here with Python 3.14.9 only; its syntax is checked for 3.10 by parsing, not by running [observed].

## 2. How to run it

Copy the single file `tools/skill-craft/skillcheck.py` next to the folder you want to read. Work on a copy of your skills, not on the original.

```
python3 -I -B skillcheck.py [options] ROOT
python3 -I -B skillcheck.py --split ORIGINAL PART [PART ...]
```

`-I` runs Python in isolated mode, so it does not import modules from the current folder or from your user settings; `-B` keeps it from writing bytecode files. `ROOT` is a folder. `ORIGINAL` and each `PART` are files.

**Output.** One line per finding on standard output, in the form `path:line: ID: message`. The line number is 0 when the finding is about a whole file. The path is `ROOT` joined with the path below it. A summary goes to standard error: `skillcheck: N skills, E errors, W warnings`. A clean run prints nothing on standard output.

**Exit codes.** 0 when there are no errors (warnings alone give 0). 1 when there is at least one error. 2 on a usage error: a missing `ROOT`, a `ROOT` that is not a folder, an unknown flag, a bad flag value.

This is the real output of `--help`:

```
python3 -I -B tools/skill-craft/skillcheck.py --help
usage: skillcheck.py [options] ROOT
       skillcheck.py --split ORIGINAL PART [PART ...]

Read-only checker for the shape of a folder of skills (rules SK1 to SK9) and a
line-loss check for a split (SP1). A proposal, not a definitive tool. Output:
path:line: ID: message. Exit 0 no errors, 1 errors, 2 usage error.

positional arguments:
  PATH                  ROOT, or with --split: ORIGINAL then one or more PART
                        files

options:
  -h, --help            show this help message and exit
  --max-description N   SK5: longest description allowed (default 1024; one
                        setup's convention is 60)
  --description-prefix TEXT
                        SK5: also demand the description start with TEXT,
                        case-sensitive (one setup's convention: 'Use when')
  --max-lines N         SK8: warn when the body has more than N lines (default
                        500)
  --min-words N         SK8: warn when the body has fewer than N words (off by
                        default)
  --max-words N         SK8: warn when the body has more than N words (off by
                        default)
  --require-when-to-use
                        SK9: demand a heading 'When to Use' in every body (one
                        setup's convention; off by default)
  --split               SP1: check that no line of ORIGINAL vanished from the
                        union of the PART files (frontmatter excluded)
  --quiet               do not print warnings on stdout (they still count in
                        the summary on stderr)
```

The exit code of that run is 0. Usage errors print a line starting `skillcheck:` on standard error and exit 2; for example, a folder that does not exist prints `skillcheck: not a directory: /nonexistent-xyz`, and `--max-lines abc` prints `skillcheck: argument --max-lines: not a whole number: 'abc'`.

## 3. Every flag

| Flag | Rule | Default | What it does | Grounding |
|------|------|---------|--------------|-----------|
| `--max-description N` | SK5 | 1024 | Changes the longest description allowed. A value below 1024 is stricter than the standard. | 1024 is official [docs: DOC20]; a lower value is a [convention]. A Hermes page names a 60-character description among the standards its `/learn` feature follows [docs: DOC25]. |
| `--description-prefix TEXT` | SK5 | off | Also demands that the description start with `TEXT`, case-sensitive. One setup uses `Use when`. | [convention] |
| `--max-lines N` | SK8 | 500 | Warns when the body has more than `N` lines. | 500 is official guidance [docs: DOC21]. |
| `--min-words N` | SK8 | off | Warns when the body has fewer than `N` words. | [convention] |
| `--max-words N` | SK8 | off | Warns when the body has more than `N` words. | [convention] |
| `--require-when-to-use` | SK9 | off | Demands a heading `When to Use` in every body. | [convention] |
| `--split` | SP1 | off | Switches to split mode (section 7). | [convention] |
| `--quiet` | all | off | Does not print warnings on standard output. They still count in the summary on standard error. | [convention] |

`--min-words` larger than `--max-words` is a usage error (exit 2). Every flag that takes a number rejects a value that is not a whole number or is below its minimum (1 for the limits, 0 for `--min-words`).

## 4. What counts as a skill

Every file named `SKILL.md` at any depth below `ROOT`, and `ROOT/SKILL.md` itself, is one skill. Folders named `.git`, `.hub` or `.archive` are skipped, and symbolic links to folders are not followed. Files are read as UTF-8; bytes that cannot be decoded are replaced, not rejected. These are choices of the checker [convention]. The open standard describes a skill as a folder with a `SKILL.md` [docs: DOC32].

## 5. The frontmatter parser (the exact subset)

The checker does not use a full YAML reader. It reads this subset, and nothing else:

- The file must start with a line `---` at byte zero. A byte-order mark, a leading blank line or leading spaces mean there is no frontmatter. The block closes at the first later line that is `---` (trailing spaces and a carriage return are ignored). The rest of the file is the body.
- Inside the block only top-level `key: value` pairs are read. A key starts in column 0, is made of letters, digits, `_`, `.` or `-`, and is followed by `:` and then a space, a line end or nothing. Blank lines and lines whose first character is `#` are skipped. A later duplicate of a key replaces the earlier one.
- A value is plain text (a trailing ` #comment` is removed), a single-quoted text (`''` is an apostrophe), a double-quoted text (the escapes `\\ \" \n \t \/ \uXXXX` are decoded; any other backslash is kept as written), or a block introduced by `>` (folded) or `|` (literal), optionally followed by a `-` or `+` and an indent digit. A block runs over the following lines indented by at least one space, or blank. Folded blocks join their lines with one space; a blank line becomes a line break. Literal blocks keep line breaks. For measuring, trailing line breaks of a block are always removed.
- Indented lines after a plain or quoted value continue that value. Indented lines under a key with an empty value are a nested structure and are skipped; the key then has an empty value. That is how a `metadata:` block is skipped.
- **Unparseable, reported as SK1:** a tab in the leading whitespace of a frontmatter line; a non-blank, non-comment top-level line that is not `key: value`; an indented line before any key; a quoted value that is never closed or has text after its closing quote that is not a comment.
- Everything else (flow collections, anchors, tags, several documents in one file) is not understood. Such a value is kept as plain text and is never evaluated.

A skill whose frontmatter is missing, unclosed or unparseable is reported as SK1 and skipped by the other rules.

## 6. The rules

Severity is **error** (exit 1) or **warning** (exit 0). "Grounding" says whether an official page backs the rule; the full table is in [GROUNDS.md](GROUNDS.md).

| Rule | Severity | Default | Grounding |
|------|----------|---------|-----------|
| SK1 | error | always | [docs: DOC29, DOC30, DOC31] for frontmatter, `name` and `description`; [convention] for the non-empty body |
| SK2 | error | always | [docs: DOC17, DOC18, DOC33] |
| SK3 | error | always | [docs: DOC19] |
| SK4 | error | always | [docs: DOC5, DOC6] and [observed] (GROUNDS, row OBS1) |
| SK5 | error | always | [docs: DOC20]; a lower ceiling or a required start is a [convention] |
| SK6 | error | always | [convention] |
| SK7 | warning | always | [convention] |
| SK8 | warning | always | [docs: DOC21] for 500 lines; the word range is a [convention] |
| SK9 | error | only with `--require-when-to-use` | [convention] |

**SK1.** The frontmatter is present, closed and parseable; it has a non-empty `name`; a non-empty `description`; and the body holds at least one character that is not whitespace. One finding per unmet element.

**SK2.** `name` is at most 64 characters and matches the pattern `^[a-z0-9]+(-[a-z0-9]+)*$`: lowercase ASCII letters, digits and single hyphens, with no hyphen at either end. The finding quotes the first 40 characters of the name.

**SK3.** `name` equals the name of the folder that holds the `SKILL.md`. For a `ROOT/SKILL.md` the folder name is the name of `ROOT` taken as an absolute path.

**SK4.** No two skills under one `ROOT` share a `name`, nested folders included. One finding for the name, placed on the first path in sorted order, that lists every path.

**SK5.** `description` is at most 1024 characters (`--max-description N` changes the ceiling). With `--description-prefix TEXT`, the description must also start with `TEXT`, case-sensitive.

**SK6.** Every support file that the body names exists. A name is a token of the form `references/...`, `templates/...`, `scripts/...` or `assets/...` (letters, digits, `_`, `.`, `/` and `-` after the folder name), written as a markdown link target, an inline code span or a bare word. The token must not be preceded by a letter, a digit, `_`, `-` or `/`; a leading `./` is allowed. Tokens inside fenced code blocks are not read: a fence opens at a line that starts, after spaces, with three or more backticks or tildes, and closes at a line that starts with the same character at least as many times; an unclosed fence runs to the end. A trailing `.`, `,` or `)` is removed from the token. A token that ends in `/` names a folder and is not checked. A token directly followed by `<` or `*` is a placeholder and is skipped. The path is resolved against the skill's folder and must exist, as a file or a folder. Each token is reported once per skill.

**SK7.** A support folder (`references`, `templates`, `scripts` or `assets`, directly inside the skill's folder) holds at least one file at any depth, yet its name does not occur anywhere in the body as a whole word. Fenced code counts. A prose use of the word counts as a mention, so this is a weak check.

**SK8.** The body has more than `--max-lines N` lines (default 500). Only when set: fewer than `--min-words` or more than `--max-words` words, counted as pieces separated by whitespace. Body lines are the lines after the closing `---`. This is not the stock linter's check in characters, which stays the stock linter's business.

**SK9.** Only with `--require-when-to-use`. The body holds a heading (one to six `#` marks, any level, outside fenced code) whose text, with trailing `#` marks removed and letter case ignored, is `when to use`. Underlined (setext) headings are not recognised.

**Left to the stock linter, on purpose.** The checker does not check for bodies shaped like incident logs, for more than 60 reference files, or for a body past about 24,000 characters. Hermes names these three as the rules of its own advisory linter, which "warn; they never block a write" [docs: DOC8].

### Worked examples (real output)

Each command was run from the page's folder on a fixture under `tests/fixtures/`, which holds invented skills. Only the line on standard output is shown, except where noted.

```
python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK1
tests/fixtures/SK1/demo-skill/SKILL.md:1: SK1: frontmatter has no non-empty `description`

python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK2
tests/fixtures/SK2/Demo_Skill/SKILL.md:2: SK2: name 'Demo_Skill' must be at most 64 characters of lowercase letters, digits and single hyphens, not starting or ending with a hyphen

python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK3
tests/fixtures/SK3/demo-skill/SKILL.md:2: SK3: name 'other-skill' differs from its folder 'demo-skill'

python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK5
tests/fixtures/SK5/demo-skill/SKILL.md:3: SK5: description has 1169 characters, more than 1024

python3 -I -B tools/skill-craft/skillcheck.py --description-prefix Use tests/fixtures/SK5-prefix
tests/fixtures/SK5-prefix/demo-skill/SKILL.md:3: SK5: description does not start with 'Use'

python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK6
tests/fixtures/SK6/demo-skill/SKILL.md:7: SK6: names a support file that does not exist: references/missing.md

python3 -I -B tools/skill-craft/skillcheck.py tests/fixtures/SK7
tests/fixtures/SK7/demo-skill/SKILL.md:0: SK7: folder scripts/ holds files but its name is not in the body

python3 -I -B tools/skill-craft/skillcheck.py --max-lines 5 tests/fixtures/SK8
tests/fixtures/SK8/demo-skill/SKILL.md:0: SK8: body has 7 lines, more than 5

python3 -I -B tools/skill-craft/skillcheck.py --require-when-to-use tests/fixtures/SK9
tests/fixtures/SK9/demo-skill/SKILL.md:0: SK9: no heading `When to Use` in the body
```

SK4 is shown in [PRACTICES.md](PRACTICES.md). The exit codes of these runs are 1, except the SK7 and SK8 runs, which print a warning and exit 0. This run, with `--quiet`, prints no line on standard output and still counts the warning:

```
python3 -I -B tools/skill-craft/skillcheck.py --quiet --max-lines 5 tests/fixtures/SK8
skillcheck: 1 skills, 0 errors, 1 warnings
```

## 7. Split mode (SP1)

`python3 -I -B skillcheck.py --split ORIGINAL PART [PART ...]` takes files, not folders. It proves only that no line vanished. It does not prove that the split is sensible [convention].

The check, in full:

1. Take every line of `ORIGINAL` after its frontmatter block. The frontmatter is excluded because a split legitimately changes the name and description lines. A file without a closed frontmatter block counts whole.
2. Normalise each line: strip leading and trailing whitespace, fold each run of whitespace to one space, and ignore a line that is empty after that.
3. Do the same for each `PART`.
4. The check passes when every normalised original line appears at least once among the normalised lines of all the parts together.
5. Otherwise, for each lost line it prints `ORIGINAL:line: SP1: line not found in any part: <first 80 characters>`, where the line number is the line in the original file, and it exits 1.

Lines that the parts added are not judged. Exit 2 on usage errors: fewer than two paths, or a path that is not a file. The summary on standard error is `skillcheck: split: N lines checked, L lost`. A worked example, with real output, is in [PRACTICES.md](PRACTICES.md), habit 2.

## 8. What it does not do

- It does not judge quality or meaning.
- It does not run any command or any script found in a skill.
- It does not edit, fix, move or delete a file.
- It does not use the network or any package outside the Python standard library.
- It does not read support files. It tests that a named path exists, and it lists the names of files in the four support folders to see whether a folder is empty; it never opens them.
- It does not compare names across different skills folders. Run it once per folder; the docs say a skill in a higher-precedence directory hides a same-named one in a lower directory [docs: DOC4].

## 9. Known false positives and limits

These are the cases found so far. A finding is a prompt to look, not a verdict. The first four are real runs on small invented folders made in a scratch area; the folder contents are described beside each one.

**SK2 reads only ASCII letters.** The standard's wording is "May only contain unicode lowercase alphanumeric characters (a-z, 0-9) and hyphens (-)" [docs: DOC33]. A name with an accented lowercase letter is reported:

```
python3 -I -B skillcheck.py accent
accent/café-notes/SKILL.md:2: SK2: name 'café-notes' must be at most 64 characters of lowercase letters, digits and single hyphens, not starting or ending with a hyphen
```

(The invented folder `accent/café-notes/` holds a skill named `café-notes`. This page does not say which reading of the standard is right.)

**SK4 reports identical copies.** Hermes says "Identical copies of one skill (a symlink view or byte-identical copy) resolve to the shallowest path." [docs: DOC6] The checker reports them anyway:

```
python3 -I -B skillcheck.py dupes
dupes/a/same-skill/SKILL.md:2: SK4: name 'same-skill' is used by 2 skills: dupes/a/same-skill/SKILL.md, dupes/b/same-skill/SKILL.md
```

(The invented folder `dupes` holds two byte-identical files, `a/same-skill/SKILL.md` and `b/same-skill/SKILL.md`.)

**SK6 reads examples as references.** A path the text gives as an example is still a named path:

```
python3 -I -B skillcheck.py example-path
example-path/demo-skill/SKILL.md:11: SK6: names a support file that does not exist: references/my-notes.md
```

(The body of the invented skill says: "A file in your own skill could be called, for example, `references/my-notes.md`." Putting the example inside a fenced code block hides it from SK6.)

**SK7 counts a prose use of the word.** A body that merely contains the word `scripts` in a sentence counts as a mention. In an invented skill whose body says "Some people dislike scripts, so this body never points the reader to any file.", with a file in `scripts/`, the checker finds nothing:

```
python3 -I -B skillcheck.py prose-mention
skillcheck: 1 skills, 0 errors, 0 warnings
```

Further limits, from reading the code and its header rather than from separate runs:

- **The parser is a subset of YAML.** A skill that relies on YAML features outside the subset of section 5 is read differently than a full YAML reader would read it.
- **Four support folders.** SK6 and SK7 know `references`, `templates`, `scripts` and `assets`. Hermes also lists `examples/` [docs: DOC34], which the checker does not read.
- **A `SKILL.md` kept as an example inside a skill counts as a skill.** The checker reads every `SKILL.md` at any depth, except below the three skipped folder names.
- **SK3 and a `ROOT/SKILL.md`.** For a skill directly in `ROOT`, the folder name is the last part of the absolute path of `ROOT`. A relative `ROOT` such as `.` is resolved first, and renaming the folder changes the result.
- **SK8 counts lines, not tokens.** The standard's second page also names a token figure [docs: DOC22], which the checker does not measure.
- **SK5 counts characters of the parsed value.** A folded or quoted description is measured after parsing, not as written in the file.
- **Output paths are as given.** If you pass an absolute `ROOT`, absolute paths appear in the output.

## 10. How to add a rule

1. Write a function, for example `check_xxx(skill, flags, out)`, that appends tuples of line, id, severity and message to `out`.
2. Call it from `check_skill()` in `skillcheck.py`.
3. Add one fixture folder under `tests/fixtures/` named for the new id, holding one invented skill that triggers it, and one test named for the rule id.
4. Add the id to the list of smoke runs in `scripts/check.sh`, and a row to the table of rules in [GROUNDS.md](GROUNDS.md) that says whether it rests on an official page, a convention or an observation.
5. Describe the rule here, exactly, as the sections above do.

## 11. Checking the checker

The page's own tests run with the Python standard library only:

```
python3 -I -B -m unittest discover -s tests -t .
```

On 2026-12-14 this printed `Ran 161 tests` and `OK`. A test copies a fixture tree, runs the checker over the copy and confirms that no file's bytes or modification time changed and that no new file appeared. `bash scripts/check.sh` runs those tests, a smoke run of the checker over each fixture, and the document, tag and privacy checks.
