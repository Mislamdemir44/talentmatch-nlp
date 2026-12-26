"""PDF, DOCX ve TXT dosyalarından metin çıkarır."""
import io
from pathlib import PurePath

from docx import Document
from pypdf import PdfReader

SUPPORTED = (".pdf", ".docx", ".txt")


class UnreadableFile(ValueError):
    """Dosya desteklenmiyor, bozuk veya içinde metin yok."""


def extract_text(content: bytes, filename: str) -> str:
    suffix = PurePath(filename or "").suffix.lower()
    if suffix not in SUPPORTED:
        raise UnreadableFile("Yalnızca PDF, DOCX ve TXT dosyaları yüklenebilir.")

    try:
        if suffix == ".pdf":
            text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(content)).pages)
        elif suffix == ".docx":
            document = Document(io.BytesIO(content))
            # CV şablonlarının çoğu bilgileri tablo içine koyar.
            cells = [cell.text for table in document.tables for row in table.rows for cell in row.cells]
            text = "\n".join([p.text for p in document.paragraphs] + list(dict.fromkeys(cells)))
        else:
            try:
                text = content.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = content.decode("cp1254", errors="replace")
    except Exception as exc:
        raise UnreadableFile("Dosya açılamadı. Bozuk veya parola korumalı olabilir.") from exc

    if not text.strip():
        raise UnreadableFile("Dosyada okunabilir metin yok. Taranmış bir görüntü olabilir.")
    return text
