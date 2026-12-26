"""Eşleştirme testleri. Dil modeli indirmemek için embedding üretimi taklit edilir."""
import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

WORDS = ["python", "react", "sql", "java"]


class FakeTensor:
    def __init__(self, array):
        self.array = array

    def cpu(self):
        return self

    def numpy(self):
        return self.array


class FakeEmbeddings:
    def generate_embeddings(self, texts):
        rows = [[float(w in t.lower()) for w in WORDS] + [0.1] for t in texts]
        return FakeTensor(np.array(rows, dtype="float32"))


@pytest.fixture
def matcher(monkeypatch):
    fake = types.ModuleType("src.nlp_processor.embeddings")
    fake.EmbeddingsGenerator = FakeEmbeddings
    monkeypatch.setitem(sys.modules, "src.nlp_processor.embeddings", fake)
    monkeypatch.delitem(sys.modules, "src.matching_engine.matcher", raising=False)
    from src.matching_engine.matcher import TalentMatcher
    return TalentMatcher(embedding_dimension=len(WORDS) + 1)


def resume(name, text, skills):
    return {"name": name, "full_text": text, "skills": skills}


def test_ids_are_assigned(matcher):
    first, second = resume("A", "python", ["python"]), resume("B", "react", ["react"])
    matcher.add_resumes_to_index([first])
    matcher.add_resumes_to_index([second])
    assert (first["id"], second["id"]) == (1, 2)


def test_best_candidate_comes_first(matcher):
    matcher.add_resumes_to_index([
        resume("Frontend", "react", ["react"]),
        resume("Data", "python sql", ["python", "sql"]),
    ])
    results = matcher.find_matching_candidates("python sql", k=5)
    assert [r["name"] for r in results] == ["Data", "Frontend"]
    assert isinstance(results[0]["resume_id"], int)


def test_explanation_counts_only_matching_skills(matcher):
    text = matcher._generate_explanation("Python and SQL", ["python", "react", "css"])
    assert text.startswith("2 beceriden 1 tanesi eşleşti.")
    assert "Eksik beceriler: sql." in text


def test_explanation_without_known_skills(matcher):
    assert "bulunamadı" in matcher._generate_explanation("Muhasebe uzmanı", ["python"])
