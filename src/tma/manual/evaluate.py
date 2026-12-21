"""Check page citations and measure retrieval at the chunk level."""

import json
from pathlib import Path

import numpy as np
import pymupdf
import yaml

from tma.manual import MODEL, Index
from tma.manual.ingest import HANDBOOK

QUESTIONS = Path("eval/retrieval_questions.yaml")


def check_quotes(questions, page_text):
    for item in questions:
        page = item["pdf_page"]
        quote = item["quote"]
        if len(quote.split()) < 8 or quote not in " ".join(page_text(page).split()):
            raise ValueError(f"Invalid quote on PDF page {page}: {quote}")


def evaluate(index, questions):
    hits = {
        name: {"recall@1": 0, "recall@5": 0} for name in ("bm25", "dense", "hybrid")
    }
    for item in questions:
        for name, scores in index.rankings(item["question"]).items():
            top = np.argsort(-scores, kind="stable")[:5]
            pages = [index.chunks[i].pdf_page for i in top]
            for k in (1, 5):
                hits[name][f"recall@{k}"] += int(item["pdf_page"] in pages[:k])
    return {
        method: {key: count / len(questions) for key, count in counts.items()}
        for method, counts in hits.items()
    }


def main():
    questions = yaml.safe_load(QUESTIONS.read_text(encoding="utf-8"))
    with pymupdf.open(HANDBOOK) as pdf:
        check_quotes(questions, lambda n: pdf[n - 1].get_text())
    index = Index()
    scores = evaluate(index, questions)
    result = {
        "model": MODEL,
        "questions": len(questions),
        "chunks": len(index.chunks),
        "skipped_pdf_pages": index.skipped,
        "scores": scores,
    }
    path = Path("results/retrieval.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n")
    for name, values in scores.items():
        print(
            f"{name}: recall@1={values['recall@1']:.4f} recall@5={values['recall@5']:.4f}"
        )


if __name__ == "__main__":
    main()
