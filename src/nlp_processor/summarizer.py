"""Metindeki en temsilci cümleleri seçerek özet çıkarır (yeni cümle üretmez)."""
import re


class Summarizer:
    def __init__(self, embeddings):
        self.embeddings = embeddings

    def summarize_text(self, text: str, sentences: int = 3) -> str:
        parts = [" ".join(p.split()) for p in re.split(r"(?<=[.!?])\s+|\n+", text)]
        parts = list(dict.fromkeys(p for p in parts if len(p.split()) >= 5))[:80]
        if len(parts) <= sentences:
            return " ".join(parts)

        vectors = self.embeddings.encode(parts)
        scores = vectors @ vectors.mean(axis=0)
        best = sorted(scores.argsort()[::-1][:sentences])
        return " ".join(parts[i] for i in best)
