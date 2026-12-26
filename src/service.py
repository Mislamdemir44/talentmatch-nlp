"""CV, ilan ve eşleştirme işlemlerini bir araya getirir."""
from .cv_parser.parser import CVParser
from .cv_parser.skills import find_skills
from .matching_engine.matcher import TalentMatcher
from .nlp_processor.summarizer import Summarizer


class TalentService:
    def __init__(self, store, embeddings):
        self.store = store
        self.embeddings = embeddings
        self.parser = CVParser()
        self.summarizer = Summarizer(embeddings)
        self.matcher = TalentMatcher(embeddings.dimension)
        self.matcher.load(store.all("resumes"))

    def parse(self, content: bytes, filename: str) -> dict:
        parsed = self.parser.parse_file(content, filename)
        parsed["summary"] = self.summarizer.summarize_text(parsed["full_text"])
        return parsed

    def add_resume(self, content: bytes, filename: str) -> dict:
        parsed = self.parse(content, filename)
        embedding = self.embeddings.encode_document(parsed["full_text"])
        record = self.store.add("resumes", {**parsed, "filename": filename, "embedding": [float(x) for x in embedding]})
        self.matcher.add(record)
        return record

    def delete_resume(self, resume_id: str) -> bool:
        deleted = self.store.delete("resumes", resume_id)
        if deleted:
            self.matcher.remove(resume_id)
        return deleted

    def add_job(self, job: dict) -> dict:
        return self.store.add("jobs", {**job, "skills": find_skills(self.job_text(job))})

    def match(self, job_text: str, k: int) -> list[dict]:
        if not self.matcher.resumes:
            return []
        return self.matcher.find(job_text, self.embeddings.encode_document(job_text), k)

    @staticmethod
    def job_text(job: dict) -> str:
        return "\n".join(filter(None, (job["title"], job["description"], job.get("requirements"))))
