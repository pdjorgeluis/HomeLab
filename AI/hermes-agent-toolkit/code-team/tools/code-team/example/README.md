# Worked example (invented)

A small invented repository, `wrapkit`, with one function `wrap(text, width)`. Every name, path, command and output line in these records is made up; nothing was run.

Three tracks, so that every record kind and every decision appears:

- **Fast lane**, `2026-03-02-width-check`: builder, verifier, gate. SHIP at fix round 0.
- **Bug lane**, `2026-03-09-long-word`: a scout RECON, then a build that the verifier sends back twice (two FIX verdicts, two FIX gates at fix rounds 0 and 1), and a SHIP at fix round 2.
- **Escalation**, `2026-03-16-tab-width`: the build after the second fix round, an ESCALATE verdict and an ESCALATE gate at fix round 2, because the open question belongs to the human.

Check them all:

```
python3 -I -B tools/code-team/codecheck.py --dir tools/code-team/example
```
