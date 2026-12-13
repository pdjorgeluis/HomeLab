"""Read-only access to a compiled library: search, read, index, log, query, suggest.

Standard library only. Nothing here writes: the library tree is never touched.
Compiled pages are the only thing ever searched or returned as knowledge; the raw/
layer is not read at all. Every constant below is a changeable default.
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Folders holding compiled pages (changeable; keep in step with the library's SCHEMA.md).
COMPILED_DIRS = ("entities", "concepts", "comparisons", "queries")
# Scoring weights (changeable): a match in the title counts most, then tags, then the body.
W_TITLE, W_TAG, W_BODY = 5.0, 3.0, 0.5
# Added to a page's score for each query word that also appears in its index.md summary.
W_INDEX_SUMMARY = 2.0
# How many pages `query` quotes, and how many `suggest` names (changeable).
QUERY_PAGES, SUGGEST_PAGES = 3, 2

STOP_WORDS = frozenset(
    "a an the and or but is are was were be been being have has had do does did will "
    "would could should may might must shall can need to of in for on with at by from "
    "as into through during before after above below between under again further then "
    "once here there when where why how all each few more most other some such no nor "
    "not only own same so than too very just now what which who whom this that these "
    "those am it its we us our you your they them their he him his she her i me my".split()
)

_NAME_OK = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
_INDEX_LINE = re.compile(r"^- \[\[([^\]]+)\]\]\s*[-\u2013\u2014]\s*(.+)$")


class LibraryError(Exception):
    """A request that cannot be answered (page not found, index missing, bad root)."""


def log_event(message: str) -> None:
    """Append one line to LIBRARY_SERVER_LOG when that variable names a file; otherwise do nothing.

    The server's own log is never placed inside the library (see server.py, which refuses that).
    """
    path = os.environ.get("LIBRARY_SERVER_LOG", "")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(message + "\n")
    except OSError as exc:
        print(f"libserver: could not write log: {exc}", file=sys.stderr)


@dataclass
class Page:
    name: str
    path: Path
    title: str = ""
    page_type: str = ""
    tags: list = field(default_factory=list)
    body: str = ""

    @property
    def summary(self) -> str:
        for line in self.body.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                return line
        return ""


def _split_frontmatter(text: str):
    """Return (frontmatter_text, body). A file with no closing fence has no frontmatter."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return "\n".join(lines[1:i]), "\n".join(lines[i + 1:]).lstrip("\n")
    return "", text


def _fm_value(block: str, key: str) -> str:
    for line in block.splitlines():
        if line.startswith(f"{key}:"):
            return line[len(key) + 1:].strip().strip("\"'")
    return ""


def _fm_list(block: str, key: str) -> list:
    items, in_list = [], False
    for line in block.splitlines():
        s = line.rstrip()
        if s.startswith(f"{key}:"):
            rest = s[len(key) + 1:].strip()
            if rest.startswith("["):
                return [i.strip().strip("\"'") for i in rest.strip("[]").split(",") if i.strip()]
            in_list = rest == ""
            continue
        if in_list:
            if s.lstrip().startswith("-"):
                items.append(s.lstrip()[1:].strip().strip("\"'"))
            elif s.strip() and not s.lstrip().startswith("#"):
                break
    return items


def _stem(token: str) -> str:
    """A very small suffix stemmer (a changeable default; search is keyword scoring, nothing more)."""
    if token.endswith(("ies", "ied")) and len(token) > 4:
        return token[:-3] + "y"
    if token.endswith("es") and len(token) > 3 and not token.endswith(("sses", "ches", "shes")):
        return token[:-2]
    if token.endswith("s") and len(token) > 3 and not token.endswith("ss"):
        return token[:-1]
    if token.endswith("ing") and len(token) > 5:
        return token[:-3]
    if token.endswith("ed") and len(token) > 4:
        return token[:-2]
    return token


def tokenize(text: str) -> list:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [_stem(w) for w in words if w not in STOP_WORDS and len(w) >= 2]


class Library:
    """A compiled library on disk, opened read-only."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise LibraryError(f"library root is not a directory: {root}")

    # -- discovery -------------------------------------------------------
    def _page_paths(self):
        for d in COMPILED_DIRS:
            folder = self.root / d
            if folder.is_dir():
                yield from sorted(p for p in folder.glob("*.md") if p.is_file() and not p.is_symlink())

    def _load(self, path: Path) -> Page:
        fm, body = _split_frontmatter(path.read_text(encoding="utf-8"))
        name = path.stem
        return Page(name=name, path=path,
                    title=_fm_value(fm, "title") or name.replace("-", " ").title(),
                    page_type=_fm_value(fm, "type"), tags=_fm_list(fm, "tags"), body=body)

    def pages(self) -> list:
        out = []
        for p in self._page_paths():
            try:
                out.append(self._load(p))
            except (OSError, UnicodeDecodeError) as exc:
                log_event(f"skip page {p.name}: {exc}")
        return out

    def _index_summaries(self) -> dict:
        path = self.root / "index.md"
        if not path.is_file():
            return {}
        out = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            m = _INDEX_LINE.match(line.strip())
            if m:
                out[m.group(1).strip()] = m.group(2).strip()
        return out

    # -- scoring ---------------------------------------------------------
    @staticmethod
    def _score(page: Page, keywords: set, query: str) -> float:
        if not keywords:
            return 0.0
        title_t, body_t = tokenize(page.title), tokenize(page.body)
        score = sum(t in keywords for t in title_t) * W_TITLE
        score += sum(t.lower() in keywords or _stem(t.lower()) in keywords for t in page.tags) * W_TAG
        score += sum(t in keywords for t in body_t) * W_BODY
        clean = " ".join(tokenize(query))
        if clean and clean in page.title.lower():
            score += 10.0
        elif any(k in page.title.lower() for k in keywords):
            score += 2.0
        if clean and clean in page.summary.lower():
            score += 4.0
        if score <= 0:  # the small preference for short pages must never create a match by itself
            return 0.0
        return score + 0.1 / max(1, len(body_t) / 1000)

    def _ranked(self, text: str, use_index: bool):
        keywords = set(tokenize(text))
        summaries = self._index_summaries() if use_index else {}
        ranked = []
        for page in self.pages():
            s = self._score(page, keywords, text)
            if use_index:
                s += W_INDEX_SUMMARY * len(keywords & set(tokenize(summaries.get(page.name, ""))))
            if s > 0:
                ranked.append((page, s))
        ranked.sort(key=lambda ps: (-ps[1], ps[0].name))
        return keywords, ranked, summaries

    # -- the five operations plus suggest --------------------------------
    def search(self, query: str, max_results: int = 5) -> str:
        log_event(f"tool=search query={query!r} max_results={max_results}")
        keywords, ranked, _ = self._ranked(query, use_index=False)
        if not keywords:
            return "[]"
        rows = [{"name": p.name, "title": p.title, "type": p.page_type, "score": round(s, 2)}
                for p, s in ranked[:max(0, int(max_results))]]
        return json.dumps(rows, ensure_ascii=False, indent=2)

    def read(self, page_name: str) -> str:
        log_event(f"tool=read page_name={page_name!r}")
        # The name is only ever compared with the stems of compiled pages; it is never joined to a path.
        if _NAME_OK.match(page_name or ""):
            for path in self._page_paths():
                if path.stem == page_name:
                    return self._load(path).body
        raise LibraryError(f"page '{page_name}' not found among compiled pages")

    def index(self) -> str:
        log_event("tool=index")
        path = self.root / "index.md"
        if not path.is_file():
            raise LibraryError("index.md not found in the library")
        return path.read_text(encoding="utf-8")

    def log(self, last_n: int = 10) -> str:
        log_event(f"tool=log last_n={last_n}")
        path = self.root / "log.md"
        if not path.is_file():
            raise LibraryError("log.md not found in the library")
        text = path.read_text(encoding="utf-8")
        entries = [e for e in re.split(r"(?=^## \[\d{4}-\d{2}-\d{2}\])", text, flags=re.M)
                   if e.startswith("## [")]
        n = max(0, int(last_n))
        return "\n".join(e.rstrip("\n") for e in (entries[-n:] if n else [])).strip()

    def query(self, question: str) -> str:
        """Extract from the best-matching compiled pages and cite them as [[wikilinks]]. It does not reason."""
        log_event(f"tool=query question={question!r}")
        keywords, ranked, _ = self._ranked(question, use_index=True)
        if not keywords:
            return "No specific keywords found in the question. Try the index to see the pages."
        if not ranked:
            return "No relevant library pages found for this question."
        lines = [f"Question: {question}", ""]
        for page, _ in ranked[:QUERY_PAGES]:
            lines.append(f"From [[{page.name}]]:")
            paras = [p.strip() for p in page.body.split("\n\n") if p.strip() and set(tokenize(p)) & keywords]
            lines.append("\n\n".join(paras[:3]) if paras else (page.summary or "(no excerpt available)"))
            lines.append("")
        return "\n".join(lines)

    def suggest(self, user_message: str, max_pages: int = SUGGEST_PAGES) -> str:
        """Names and one-line index summaries of matching COMPILED pages; never page or raw text."""
        log_event(f"suggest query={user_message!r}")
        _, ranked, summaries = self._ranked(user_message, use_index=True)
        if not ranked:
            return ""
        parts = []
        for page, _ in ranked[:max_pages]:
            s = summaries.get(page.name, "")
            parts.append(f"[[{page.name}]] ({s})" if s else f"[[{page.name}]]")
        return "Relevant library pages: " + ", ".join(parts) + ". Read them for context."
