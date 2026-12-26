import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class FakeEmbeddings:
    """Kelime sayımına dayalı basit vektör; model indirmeden hızlı test sağlar."""
    dimension = 384

    def encode(self, texts):
        out = np.full((len(texts), self.dimension), 1e-3, dtype="float32")
        for row, text in zip(out, texts):
            for word in text.lower().split():
                row[int(hashlib.md5(word.strip(".,:").encode()).hexdigest(), 16) % self.dimension] += 1
        return out / np.linalg.norm(out, axis=1, keepdims=True)

    def encode_document(self, text):
        return self.encode([text])[0]


@pytest.fixture
def embeddings():
    return FakeEmbeddings()
