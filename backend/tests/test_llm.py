from app.rag.llm import make_groq_llm


def test_no_api_key_means_no_llm(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    assert make_groq_llm() is None