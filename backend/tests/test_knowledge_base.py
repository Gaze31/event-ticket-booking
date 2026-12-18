from app.rag.knowledge_base import KnowledgeBase

FAKE_VECTORS = {
    "Refunds: cancel any time": [1, 0],
    "Entry: gates open at 6": [0, 1],
    "can I cancel?": [1, 0.1],
    "capital of France": [-1, -1],
}


def fake_embed(texts):
    return [FAKE_VECTORS[text] for text in texts]


def test_retrieve_returns_the_best_chunk_first():
    kb = KnowledgeBase(
        ["Refunds: cancel any time", "Entry: gates open at 6"], embed=fake_embed
    )

    results = kb.retrieve("can I cancel?", k=2, min_score=0.0)

    assert results[0][0] == "Refunds: cancel any time"


def test_low_scoring_chunks_are_dropped():
    kb = KnowledgeBase(
        ["Refunds: cancel any time", "Entry: gates open at 6"], embed=fake_embed
    )

    results = kb.retrieve("capital of France", min_score=0.5)

    assert results == []


def test_empty_knowledge_base_returns_nothing():
    kb = KnowledgeBase([], embed=fake_embed)

    assert kb.retrieve("can I cancel?") == []