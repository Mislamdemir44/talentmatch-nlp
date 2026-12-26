"""Metinleri vektöre çevirir."""
import numpy as np

# Türkçe dahil 50'den fazla dili destekler; Türkçe CV ile İngilizce ilan karşılaştırılabilir.
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class EmbeddingsGenerator:
    dimension = 384

    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name
        self._loaded = None

    def _load(self):
        # Model yaklaşık 470 MB; ilk kullanımda yüklenir.
        if self._loaded is None:
            from transformers import AutoModel, AutoTokenizer
            self._loaded = AutoTokenizer.from_pretrained(self.model_name), AutoModel.from_pretrained(self.model_name).eval()
        return self._loaded

    def encode(self, texts: list[str]) -> np.ndarray:
        """Her metin için uzunluğu 1 olan bir vektör döndürür."""
        import torch

        tokenizer, model = self._load()
        vectors = []
        for start in range(0, len(texts), 16):
            batch = tokenizer(texts[start:start + 16], padding=True, truncation=True, max_length=128, return_tensors="pt")
            with torch.no_grad():
                output = model(**batch).last_hidden_state
            mask = batch["attention_mask"].unsqueeze(-1).float()
            vectors.append(((output * mask).sum(1) / mask.sum(1).clamp(min=1e-9)).numpy())
        matrix = np.concatenate(vectors).astype("float32")
        return matrix / np.linalg.norm(matrix, axis=1, keepdims=True).clip(min=1e-9)

    def encode_document(self, text: str) -> np.ndarray:
        """Uzun metni parçalara bölüp parçaların ortalamasını alır; model tek seferde 128 parçacık okuyabilir."""
        words = text.split()
        chunks = [" ".join(words[i:i + 80]) for i in range(0, len(words), 80)] or [""]
        mean = self.encode(chunks[:40]).mean(axis=0)
        return mean / max(float(np.linalg.norm(mean)), 1e-9)
