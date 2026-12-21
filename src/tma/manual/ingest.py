"""Extract citation-ready chunks without crossing PDF page boundaries."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pymupdf

HANDBOOK = Path("data/raw/faa/FAA-H-8083-32B.pdf")
LABEL = r"(?:\d+|[A-Z])-\d+"
REFERENCE = re.compile(r"\.{3,}|" + LABEL + r"$")


@dataclass(frozen=True)
class Chunk:
    pdf_page: int
    text: str
    printed_page: str | None = None


def printed_label(text: str) -> str | None:
    lines = text.strip().splitlines()
    for line in lines[:1] + lines[-1:]:
        if re.fullmatch(LABEL, line.strip()):
            return line.strip()
    return None


def is_directory(text: str) -> bool:
    """Skip contents/index pages when at least half of 5+ lines look like entries."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return len(lines) >= 5 and sum(bool(REFERENCE.search(s)) for s in lines) * 2 >= len(
        lines
    )


def chunks(
    path: Path, max_words: int = 250, *, skipped: list[int] | None = None
) -> Iterator[Chunk]:
    """Use one-based PDF page numbers, including front matter."""
    if max_words < 1:
        raise ValueError("max_words must be positive")
    with pymupdf.open(path) as document:
        for number, page in enumerate(document, start=1):
            text = page.get_text()
            if is_directory(text):
                if skipped is not None:
                    skipped.append(number)
                continue
            label = printed_label(text)
            words = text.split()
            for start in range(0, len(words), max_words):
                yield Chunk(number, " ".join(words[start : start + max_words]), label)
