import numpy as np

def cosine_scores(query_vector, chunk_vectors) -> np.ndarray:
    query = np.asarray(query_vector, dtype=float)
    chunks = np.asarray(chunk_vectors, dtype=float)
    query = query / np.linalg.norm(query)
    chunks = chunks / np.linalg.norm(chunks, axis = 1, keepdims=True)
    return chunks @ query

def top_k(query_vector, chunk_vectors, k:int = 3) -> list[tuple[int, float]]:
    scores = cosine_scores(query_vector, chunk_vectors)
    best = np.argsort(scores)[::-1][:k]
    return [(int(i), float(scores[i])) for i in best]