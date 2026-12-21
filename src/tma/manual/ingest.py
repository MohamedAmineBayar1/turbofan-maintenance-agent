"""Extract citation-ready chunks without crossing PDF page boundaries."""

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pymupdf


@dataclass(frozen=True)
class Chunk:
    page: int
    text: str


def chunks(path: Path, max_words: int = 250) -> Iterator[Chunk]:
    """Use one-based PDF page numbers, including front matter."""
    if max_words < 1:
        raise ValueError("max_words must be positive")
    with pymupdf.open(path) as document:
        for number, page in enumerate(document, start=1):
            words = page.get_text("text", sort=True).split()
            for start in range(0, len(words), max_words):
                yield Chunk(number, " ".join(words[start : start + max_words]))
