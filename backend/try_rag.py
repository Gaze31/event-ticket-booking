from pathlib import Path

from app.rag.chunker import split_into_chunks
from app.rag.embedder import embed_texts
from app.rag.search import top_k

text = Path("data/policies.md").read_text()
chunks = split_into_chunks(text)
chunk_vectors = embed_texts(chunks)

questions = [
    "How many tickets can I buy at once?",
    "Can I get my seats back if I cancel?",
    "What time do the doors open?",
    "What is the capital of France?",
    "Can I bring my dog to the concert?",
    "How do I bake a chocolate cake?",
]

for question in questions:
    query_vector = embed_texts([question])[0]
    print("\nQ:", question)
    for index, score in top_k(query_vector, chunk_vectors, k=2):
        print(f"  {score:.2f}  {chunks[index][:70]}")