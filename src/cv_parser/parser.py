
import spacy
import re
from .utils import extract_text_from_pdf, extract_text_from_docx

class CVParser:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Downloading en_core_web_sm model...")
            spacy.cli.download("en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")

    def parse_cv(self, file_path):
        text = ""
        if file_path.endswith(".pdf"):
            text = extract_text_from_pdf(file_path)
        elif file_path.endswith(".docx"):
            text = extract_text_from_docx(file_path)
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

        doc = self.nlp(text)
        
        # Basic extraction using spaCy and regex
        name = self._extract_name(doc)
        contact_info = self._extract_contact_info(text)
        education = self._extract_education(doc)
        experience = self._extract_experience(doc)
        skills = self._extract_skills(text)

        return {
            "full_text": text,
            "name": name,
            "contact_info": contact_info,
            "education": education,
            "experience": experience,
            "skills": skills
        }

    def _extract_name(self, doc):
        # Simple name extraction (can be improved with more sophisticated methods)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None

    def _extract_contact_info(self, text):
        email = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        phone = re.findall(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", text)
        return {"email": email, "phone": phone}

    def _extract_education(self, doc):
        education_keywords = ["education", "university", "college", "degree", "bachelor", "master", "phd"]
        education_sections = []
        for sent in doc.sents:
            if any(keyword in sent.text.lower() for keyword in education_keywords):
                education_sections.append(sent.text.strip())
        return education_sections

    def _extract_experience(self, doc):
        experience_keywords = ["experience", "work history", "employment", "job title", "company"]
        experience_sections = []
        for sent in doc.sents:
            if any(keyword in sent.text.lower() for keyword in experience_keywords):
                experience_sections.append(sent.text.strip())
        return experience_sections

    def _extract_skills(self, text):
        # This is a very basic example. A real-world scenario would use a predefined list of skills or a more advanced NLP approach.
        skills_keywords = ["python", "java", "c++", "sql", "nlp", "machine learning", "deep learning", "docker", "aws", "azure", "javascript", "react", "angular", "vue", "html", "css"]
        found_skills = [skill for skill in skills_keywords if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE)]
        return found_skills



