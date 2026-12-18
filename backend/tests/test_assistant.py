import pytest

from app.main import app
from app.rag.knowledge_base import KnowledgeBase
from app.routers.assistant import get_knowledge_base, get_llm
from app.rag.llm import LLMUnavailable

FAKE_VECTORS = {
    "Refunds: cancel any time": [1, 0],
    "can I cancel?": [1, 0.1],
    "capital of France?": [-1, -1],
}


@pytest.fixture
def fake_assistant():
    def fake_embed(texts):
        return [FAKE_VECTORS[text] for text in texts]

    kb = KnowledgeBase(["Refunds: cancel any time"], embed=fake_embed)
    app.dependency_overrides[get_knowledge_base] = lambda: kb
    app.dependency_overrides[get_llm] = lambda: (lambda prompt: "Yes, any time [1].")
    yield
    app.dependency_overrides.pop(get_knowledge_base, None)
    app.dependency_overrides.pop(get_llm, None)


def ask(client, headers, question):
    return client.post(
        "/api/assistant/ask", json={"question": question}, headers=headers
    )


def test_assistant_answers_from_sources(client, user_headers, fake_assistant):
    response = ask(client, user_headers, "can I cancel?")

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "Yes, any time [1]."
    assert body["sources"] == ["Refunds: cancel any time"]


def test_assistant_says_dont_know_when_nothing_matches(
    client, user_headers, fake_assistant
):
    response = ask(client, user_headers, "capital of France?")

    body = response.json()
    assert body["sources"] == []
    assert "don't know" in body["answer"].lower()


def test_assistant_requires_login(client, fake_assistant):
    response = client.post("/api/assistant/ask", json={"question": "can I cancel?"})

    assert response.status_code == 401


def test_question_must_not_be_empty(client, user_headers, fake_assistant):
    response = ask(client, user_headers, "")

    assert response.status_code == 422

def test_assistant_returns_503_when_llm_is_down(client, user_headers, fake_assistant):
    def broken_llm(prompt):
        raise LLMUnavailable("down")

    app.dependency_overrides[get_llm] = lambda: broken_llm

    response = ask(client, user_headers, "can I cancel?")

    assert response.status_code == 503    