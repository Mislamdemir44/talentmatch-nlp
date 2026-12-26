"""CV metninden ad, iletişim, eğitim, deneyim ve beceri bilgilerini çıkarır."""
import re

from .reader import extract_text
from .skills import find_skills

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?<![\w+])(?:\+?\d{1,3}[\s.-]?)?\(?0?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}(?!\w)")

SECTIONS = {
    "education": ("education", "academic background", "eğitim", "eğitim bilgileri", "öğrenim"),
    "experience": ("experience", "work experience", "professional experience", "employment", "employment history", "work history",
                   "deneyim", "iş deneyimi", "iş deneyimleri", "profesyonel deneyim", "tecrübe", "iş tecrübesi"),
    "other": ("skills", "technical skills", "projects", "certificates", "certifications", "languages", "references", "summary",
              "profile", "about", "about me", "contact", "interests", "hobbies", "beceriler", "yetenekler", "teknik beceriler",
              "yetkinlikler", "projeler", "sertifikalar", "diller", "yabancı dil", "referanslar", "özet", "profil", "hakkımda",
              "iletişim", "ilgi alanları", "hobiler"),
}
NOT_A_NAME = {"curriculum", "vitae", "resume", "cv", "özgeçmiş", "ozgecmis", "profile", "profil"}


def _lower(text: str) -> str:
    return text.replace("İ", "i").replace("I", "ı").lower()


def _section_of(line: str) -> str | None:
    title = line.strip(" \t:•-–—|#*")
    # "EXPERIENCE" İngilizce, "EĞİTİM" Türkçe kurallarla küçültülmeli; ikisi de denenir.
    forms = {title.lower(), _lower(title)}
    return next((name for name, titles in SECTIONS.items() if forms & set(titles)), None)


class CVParser:
    def __init__(self):
        # spaCy isteğe bağlıdır: ad ilk satırlardan bulunamazsa devreye girer.
        try:
            import spacy
            self.nlp = spacy.load("en_core_web_sm")
        except (ImportError, OSError):
            self.nlp = None

    def parse_file(self, content: bytes, filename: str) -> dict:
        return self.parse_text(extract_text(content, filename))

    def parse_text(self, text: str) -> dict:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        sections = self._split_sections(lines)
        return {
            "full_text": text,
            "name": self._find_name(lines, text),
            "contact_info": {
                "email": list(dict.fromkeys(EMAIL.findall(text))),
                "phone": list(dict.fromkeys(m.strip() for m in PHONE.findall(text))),
            },
            "education": sections["education"],
            "experience": sections["experience"],
            "skills": find_skills(text),
        }

    @staticmethod
    def _split_sections(lines: list[str]) -> dict[str, list[str]]:
        found: dict[str, list[str]] = {name: [] for name in SECTIONS}
        current = "other"
        for line in lines:
            title = _section_of(line)
            if title:
                current = title
            else:
                found[current].append(line)
        return found

    def _find_name(self, lines: list[str], text: str) -> str | None:
        for line in lines[:6]:
            candidate = re.sub(r"^(?:name|full name|ad[ıi]?(?: soyad[ıi]?)?|isim)\s*:\s*", "", line, flags=re.IGNORECASE)
            words = candidate.split()
            if (2 <= len(words) <= 4
                    and all(re.fullmatch(r"[^\W\d_][^\W\d_.'’-]*\.?", w) and w[0].isupper() for w in words)
                    and not {_lower(w) for w in words} & NOT_A_NAME
                    and not {w.lower() for w in words} & NOT_A_NAME
                    and _section_of(candidate) is None
                    and not find_skills(candidate)):
                return candidate
        if self.nlp:
            return next((ent.text for ent in self.nlp(text[:2000]).ents if ent.label_ == "PERSON"), None)
        return None
