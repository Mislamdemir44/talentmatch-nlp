
from ..nlp_processor.embeddings import EmbeddingsGenerator
from .faiss_index import FAISSIndex
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class TalentMatcher:
    def __init__(self, embedding_dimension=384):
        self.embeddings_generator = EmbeddingsGenerator()
        self.faiss_index = FAISSIndex(embedding_dimension)

    def add_resumes_to_index(self, resumes_data):
        # resumes_data is a list of dictionaries, each with 'full_text' and other metadata
        next_id = len(self.faiss_index.metadata) + 1
        for offset, resume in enumerate(resumes_data):
            if resume.get("id") is None:
                resume["id"] = next_id + offset
        texts = [resume["full_text"] for resume in resumes_data]
        embeddings = self.embeddings_generator.generate_embeddings(texts).cpu().numpy()
        self.faiss_index.add_vectors(embeddings, resumes_data)

    def find_matching_candidates(self, job_description_text, k=5):
        job_embedding = self.embeddings_generator.generate_embeddings([job_description_text]).cpu().numpy()[0]
        search_results = self.faiss_index.search(job_embedding, k=k)

        matched_candidates = []
        for result in search_results:
            resume_metadata = result["metadata"]
            resume_embedding = self.faiss_index.vectors[result["index"]]
            
            # Calculate cosine similarity
            similarity_score = cosine_similarity(job_embedding.reshape(1, -1), resume_embedding.reshape(1, -1))[0][0]
            
            # Basic explanation (can be improved with more advanced NLP techniques)
            explanation = self._generate_explanation(job_description_text, resume_metadata["skills"])

            matched_candidates.append({
                "resume_id": resume_metadata.get("id"), # Assuming an 'id' field in resume metadata
                "name": resume_metadata.get("name"),
                "similarity_percentage": round(float(similarity_score) * 100, 2),
                "explanation": explanation,
                "full_resume_data": resume_metadata
            })
        return matched_candidates

    def _generate_explanation(self, job_description, resume_skills):
        job_skills_keywords = ["python", "java", "sql", "nlp", "machine learning", "docker", "aws", "fastapi", "mongodb"]
        job_skills = [skill for skill in job_skills_keywords if skill.lower() in job_description.lower()]
        
        missing_skills = [skill for skill in job_skills if skill not in resume_skills]
        
        if not job_skills:
            return "İlanda bilinen bir beceri bulunamadı; puan yalnızca metin benzerliğine dayanıyor."

        matched_count = len(job_skills) - len(missing_skills)
        explanation = f"{len(job_skills)} beceriden {matched_count} tanesi eşleşti. "
        if missing_skills:
            explanation += f"Eksik beceriler: {', '.join(missing_skills)}."
        else:
            explanation += "Tüm ana beceriler mevcut."
        
        return explanation


