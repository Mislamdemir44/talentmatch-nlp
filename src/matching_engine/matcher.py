"""Adayları ilan metnine göre sıralar."""
import faiss
import numpy as np

from ..cv_parser.skills import find_skills

TEXT_WEIGHT = 0.6
SKILL_WEIGHT = 0.4


class TalentMatcher:
    """FAISS dizinini tutar. Vektörler birim uzunlukta olduğu için iç çarpım kosinüs benzerliğidir."""

    def __init__(self, dimension: int):
        self.dimension = dimension
        self.load([])

    def load(self, resumes: list[dict]) -> None:
        self.resumes = list(resumes)
        self.index = faiss.IndexFlatIP(self.dimension)
        if self.resumes:
            self.index.add(np.array([r["embedding"] for r in self.resumes], dtype="float32"))

    def add(self, resume: dict) -> None:
        self.resumes.append(resume)
        self.index.add(np.array([resume["embedding"]], dtype="float32"))

    def remove(self, resume_id: str) -> None:
        self.load([r for r in self.resumes if r["id"] != resume_id])

    def find(self, job_text: str, job_vector: np.ndarray, k: int = 5) -> list[dict]:
        if not self.resumes:
            return []
        similarities, positions = self.index.search(np.array([job_vector], dtype="float32"), len(self.resumes))
        wanted = find_skills(job_text)
        results = [self._score(self.resumes[p], float(s), wanted) for s, p in zip(similarities[0], positions[0])]
        return sorted(results, key=lambda r: r["score"], reverse=True)[:k]

    @staticmethod
    def _score(resume: dict, similarity: float, wanted: list[str]) -> dict:
        matched = [s for s in wanted if s in resume["skills"]]
        missing = [s for s in wanted if s not in resume["skills"]]
        similarity = max(0.0, min(1.0, similarity))
        if wanted:
            score = TEXT_WEIGHT * similarity + SKILL_WEIGHT * len(matched) / len(wanted)
            explanation = f"İlandaki {len(wanted)} beceriden {len(matched)} tanesi CV'de var."
        else:
            score = similarity
            explanation = "İlanda bilinen bir beceri bulunamadı; puan yalnızca metin benzerliğine dayanıyor."
        return {
            "resume_id": resume["id"], "name": resume["name"], "score": round(score * 100, 1),
            "text_similarity": round(similarity * 100, 1),
            "matched_skills": matched, "missing_skills": missing, "explanation": explanation,
        }
