import json
from pathlib import Path

import pymupdf
import pytest
import yaml

from tma.manual import Index
from tma.manual.evaluate import QUESTIONS, check_quotes, evaluate
from tma.manual.ingest import printed_label


@pytest.mark.parametrize(
    "text, expected",
    [
        ("4-45\nIgnition", "4-45"),
        ("Engines\n1-2\n", "1-2"),
        ("G-7\nGlossary", "G-7"),
        ("See Figure 1-2", None),
        ("", None),
    ],
)
def test_labels(text, expected):
    assert printed_label(text) == expected


def test_quotes_against_handbook_excerpts():
    questions = yaml.safe_load(QUESTIONS.read_text(encoding="utf-8"))
    assert len(questions) >= 25
    excerpts = json.loads(
        Path(__file__).with_name("handbook_excerpts.json").read_text()
    )
    check_quotes(questions, lambda n: excerpts[str(n)])
    with pytest.raises(ValueError):
        check_quotes(questions, lambda n: "unrelated text")


class FakeEmbedder:
    def embed(self, texts, batch_size):
        return [[1, 0] if "oil" in t else [0, 1] for t in texts]

    def query_embed(self, query):
        return [[1, 0]]


def test_retrieval_and_cache(tmp_path):
    path = tmp_path / "book.pdf"
    with pymupdf.open() as pdf:
        for text in [
            "Contents\nA....1-1\nB....1-2\nC....1-3\nD....1-4",
            "1-1\nfuel nozzle",
            "1-2\noil pump",
            "1-3\nstarter",
        ]:
            pdf.new_page().insert_text((60, 60), text)
        pdf.save(path)
    cache = tmp_path / "cache/index.joblib"
    embedder = FakeEmbedder()
    index = Index(path, embedder=embedder, cache=cache)
    assert index.skipped == [1]
    hit = index.search("oil", 1)[0]
    assert hit == {
        "pdf_page": 3,
        "printed_page": "1-2",
        "text": "1-2 oil pump",
        "score": 2 / 61,
    }
    embedder.embed = None
    cached = Index(path, embedder=embedder, cache=cache)
    result = evaluate(cached, [{"question": "oil", "pdf_page": 3}])
    assert all(scores == {"recall@1": 1, "recall@5": 1} for scores in result.values())
