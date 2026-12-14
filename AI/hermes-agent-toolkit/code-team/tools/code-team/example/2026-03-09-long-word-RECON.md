# RECON Where does wrap() split a word longer than the width

Question: What does wrap() do with a single word that is longer than the line width, and where is that decided?
Files changed: none

## Findings

- `wrap()` appends a word to the current line when it fits, otherwise starts a new line with that word, whole [src/wrapkit/core.py:18]
- A word longer than `width` therefore becomes a line longer than `width` [src/wrapkit/core.py:22]
- No test covers a word longer than `width` [grep -n long tests/test_wrap.py -> "(no match)"]

## Commands run

- `grep -n "def wrap" src/wrapkit/core.py` -> "14:def wrap(text, width):"
- `python3 -c "import wrapkit; print(wrapkit.wrap('abcdefghij', 4))"` -> "['abcdefghij']"

## Unknowns

- Whether callers rely on long words staying whole: the search covered this repository only.
