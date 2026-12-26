import io

import pytest
from docx import Document

from src.cv_parser.parser import CVParser
from src.cv_parser.reader import UnreadableFile, extract_text
from src.cv_parser.skills import find_skills

TURKISH = """ÖZGEÇMİŞ
Ayşe Işık
ayse.isik@example.com | +90 532 123 45 67

EĞİTİM
İnönü Üniversitesi, Bilgisayar Mühendisliği

İŞ DENEYİMİ
Örnek Yazılım, Backend Geliştirici

BECERİLER
Python, FastAPI, PostgreSQL, Docker, C#
"""


@pytest.fixture(scope="module")
def parser():
    return CVParser()


def test_turkish_cv(parser):
    cv = parser.parse_text(TURKISH)
    assert cv["name"] == "Ayşe Işık"
    assert cv["contact_info"] == {"email": ["ayse.isik@example.com"], "phone": ["+90 532 123 45 67"]}
    assert cv["education"] == ["İnönü Üniversitesi, Bilgisayar Mühendisliği"]
    assert cv["experience"] == ["Örnek Yazılım, Backend Geliştirici"]
    assert set(cv["skills"]) == {"Python", "FastAPI", "PostgreSQL", "Docker", "C#"}


def test_english_cv(parser):
    cv = parser.parse_text("John Doe\n(555) 123-4567\nEXPERIENCE\nDeveloper at Example\nEDUCATION\nBSc\nSKILLS\nJava")
    assert (cv["name"], cv["contact_info"]["phone"]) == ("John Doe", ["(555) 123-4567"])
    assert (cv["experience"], cv["education"]) == (["Developer at Example"], ["BSc"])


def test_skills_are_whole_words():
    assert find_skills("JavaScript ve C++") == ["JavaScript", "C++"]
    assert "Java" in find_skills("Java, Spring Boot.")
    assert ".NET" in find_skills("Deneyim: .NET Core")
    assert find_skills("digital rusty reactive") == []


def test_docx_tables_are_read():
    document = Document()
    document.add_paragraph("Ali Veli")
    document.add_table(rows=1, cols=1).cell(0, 0).text = "Kotlin"
    buffer = io.BytesIO()
    document.save(buffer)
    assert "Kotlin" in extract_text(buffer.getvalue(), "cv.DOCX")


@pytest.mark.parametrize("content, name", [(b"x", "cv.exe"), (b"bozuk", "cv.pdf"), (b"  ", "bos.txt")])
def test_unreadable_files(content, name):
    with pytest.raises(UnreadableFile):
        extract_text(content, name)
