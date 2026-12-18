from app.rag.embedder import embed_texts
from app.rag.search import top_k

class KnowledgeBase:
    def __init__(self, chunks: list[str], embed=embed_texts):
        self.chunks = chunks
        self.embed = embed
        self.vectors = embed(chunks) if chunks else []

    def retrieve(self, question:str, k: int = 3, min_score: float = 0.5):
        if not self.chunks:
            return []
        query_vector = self.embed([question])[0]
        results = top_k(query_vector, self.vectors, k=k)
        return [
            (self.chunks[index], score)
            for index, score in results
            if score >= min_score
        ]    