from app.rag.answer import NO_ANSWER, answer_question, build_prompt


class FakeKnowledgeBase:
    def __init__(self, results):
        self.results = results

    def retrieve(self, question, k=3, min_score=0.5):
        return self.results


def test_prompt_contains_the_question_and_numbered_sources():
    prompt = build_prompt("Can I cancel?", ["Refunds: any time", "Entry: 6 pm"])

    assert "Can I cancel?" in prompt
    assert "[1] Refunds: any time" in prompt
    assert "[2] Entry: 6 pm" in prompt
    assert NO_ANSWER in prompt


def test_answer_uses_the_llm_and_returns_sources():
    kb = FakeKnowledgeBase([("Refunds: any time", 0.8)])
    prompts = []

    def fake_llm(prompt):
        prompts.append(prompt)
        return "Yes, any time [1]."

    result = answer_question("Can I cancel?", kb, fake_llm)

    assert result == {
        "answer": "Yes, any time [1].",
        "sources": ["Refunds: any time"],
    }
    assert "Refunds: any time" in prompts[0]


def test_no_relevant_sources_means_no_llm_call():
    kb = FakeKnowledgeBase([])

    def fake_llm(prompt):
        raise AssertionError("LLM should not be called")

    result = answer_question("capital of France?", kb, fake_llm)

    assert result == {"answer": NO_ANSWER, "sources": []}

def test_refusal_from_the_llm_returns_no_sources():
    kb = FakeKnowledgeBase([("Entry: gates open at 6", 0.6)])

    def fake_llm(prompt):
        return "I don't know based on the event policies. [1]"

    result = answer_question("Can I bring my dog?", kb, fake_llm)

    assert result == {"answer": NO_ANSWER, "sources": []}