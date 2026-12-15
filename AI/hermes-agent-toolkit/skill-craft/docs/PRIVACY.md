# Privacy: what the checker reads, writes and sends

**Abstract.** The checker reads only the folder you point it at, or, in split mode, the files you name. It prints paths, line numbers, rule ids and short excerpts of your skill text to your terminal, and it writes nothing and contacts nothing. This page collects nothing either. If your skill text is private, treat the checker's output as private too, and do not paste it into a public place.

As of 2026-12-14, from reading the checker's source and running it on invented folders. Hermes v0.22.6 is the version read.
Tested on Hermes v0.22.6 only, accessed 2026-12-14; other versions are untested.
Tested on Hermes only; other targets follow the vendors' documented conventions and are untested.

## 1. What the checker reads

- **The folder you give it (`ROOT`).** It walks the folder and everything below it, except folders named `.git`, `.hub` or `.archive`, and it does not follow symbolic links to folders. It opens each file named `SKILL.md` and reads the whole file [convention].
- **Names, not contents, of support files.** To test a path that a body names, and to see whether a support folder (`references`, `templates`, `scripts`, `assets`) holds a file, it checks that paths exist and lists file names. It never opens a support file.
- **Paths written in a body.** A body can name a path with `..` in it, which can lead outside the skill's folder. The checker only tests whether the path exists. When it does not, the finding prints the path text from the body.
- **In split mode, the files you name** (the original and the parts) and nothing else.
- It does not read your Hermes configuration, your environment file, your logs or the task board, and it does not run any Hermes command.

## 2. What the checker prints

Everything goes to your terminal, in two streams: findings on standard output and a one-line summary on standard error. A finding can contain:

- the path of the skill, as you gave `ROOT` (an absolute `ROOT` puts absolute paths, with your user name, in every line);
- the line number and the rule id;
- the first 40 characters of a `name` (SK2, SK3, SK4) and the names of folders;
- the text you passed to `--description-prefix` (SK5);
- the path text taken from a body (SK6);
- in split mode, the first 80 characters of each line of the original that no part holds (SP1). This is the one place where the checker prints a piece of your skill's body text.

If you share output with someone, read it first. A relative `ROOT`, run from the folder that holds a copy, keeps your home folder out of the paths [convention].

## 3. What the checker writes

Nothing. It opens files for reading and writes only to standard output and standard error. It keeps no log, no cache and no state, and it is run with `-B` so that Python writes no bytecode file next to it. The page's tests copy a fixture tree, run the checker on the copy and confirm that no file's bytes or modification time changed and that no new file appeared [observed] (the test is part of the page's own suite; its result was `OK` on 2026-12-14).

## 4. What leaves the machine

Nothing. The checker imports only modules of the Python standard library and has no code that opens a network connection [observed] (read from its source; the page's check script lists every import and fails if one is outside the standard library).

The two Hermes commands that the decision table of [ADOPTION.md](ADOPTION.md) names print help or version text [help: HLP1, HLP2]. This page did not observe whether they contact anything. The fuller output of the version command, beyond its first line, includes the local install path; do not paste it into a public place [help: HLP1].

## 5. Secrets

The checker does not look for secrets and does not remove them from what it prints. A skill is a text file, and a person may have put anything in it. Review the output of a run on private skills before you share it.

The page's own check script includes a privacy scan of the page's folder. It looks for secret-shaped text, email addresses, private network addresses and home-folder paths, and it reads an optional private word list from the file named by the `SC_TERMS_FILE` variable. The page ships no such list. The scan prints the file and line of a finding and never the matched text [convention].

## 6. What this page collects

Nothing. It has no analytics, no telemetry and no accounts. The documents quote official pages and show output from invented folders only; no skill from any real library is quoted, copied or paraphrased in them or in the fixtures.
