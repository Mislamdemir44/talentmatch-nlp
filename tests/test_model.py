"""Gerçek dil modeliyle deneme. Modeli indirir (yaklaşık 470 MB): RUN_MODEL_TESTS=1 pytest tests/test_model.py"""
import os

import pytest

pytestmark = pytest.mark.skipif(not os.getenv("RUN_MODEL_TESTS"), reason="RUN_MODEL_TESTS tanımlı değil")


def test_turkish_job_finds_the_right_english_cv(tmp_path):
    from src.database.sqlite_store import SQLiteStore
    from src.nlp_processor.embeddings import EmbeddingsGenerator
    from src.service import TalentService

    service = TalentService(SQLiteStore(tmp_path / "t.db"), EmbeddingsGenerator())
    service.add_resume(b"Jane Baker\nPastry chef. I bake cakes and manage a restaurant kitchen every day.", "chef.txt")
    service.add_resume(b"John Coder\nI design backend web services and maintain databases for banking software.", "dev.txt")
    # İlanda listedeki becerilerden hiçbiri geçmiyor; sıralamayı yalnızca anlam belirler.
    results = service.match("Sunucu tarafı yazılım geliştirici arıyoruz. Bankacılık uygulamalarında çalışacak.", 2)
    assert [r["name"] for r in results] == ["John Coder", "Jane Baker"]
    assert results[0]["text_similarity"] > results[1]["text_similarity"] + 10
