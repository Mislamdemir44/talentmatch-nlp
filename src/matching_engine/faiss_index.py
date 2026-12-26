
import faiss
import numpy as np

class FAISSIndex:
    def __init__(self, dimension):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension) # L2 distance for similarity search
        self.vectors = []
        self.metadata = []

    def add_vectors(self, new_vectors, new_metadata=None):
        new_vectors = np.array(new_vectors).astype("float32")
        self.index.add(new_vectors)
        self.vectors.extend(new_vectors)
        if new_metadata is not None:
            self.metadata.extend(new_metadata)
        else:
            self.metadata.extend([None] * len(new_vectors))

    def search(self, query_vector, k=5):
        query_vector = np.array([query_vector]).astype("float32")
        distances, indices = self.index.search(query_vector, k)
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1: # -1 indicates no result found
                results.append({
                    "index": int(idx),
                    "distance": float(distances[0][i]),
                    "metadata": self.metadata[idx] if self.metadata else None
                })
        return results

    def save_index(self, path):
        faiss.write_index(self.index, path)

    def load_index(self, path):
        self.index = faiss.read_index(path)

    def get_all_vectors(self):
        return np.array(self.vectors)

    def get_all_metadata(self):
        return self.metadata


