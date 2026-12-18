from pathlib import Path

from app.rag.answer import answer_question
from app.rag.chunker import split_into_chunks
from app.rag.knowledge_base import KnowledgeBase
from app.rag.llm import make_groq_llm

kb = KnowledgeBase(split_into_chunks(Path("data/policies.md").read_text()))
llm = make_groq_llm()

questions = [
    "How many tickets can I buy at once?",
    "If I cancel, do the seats go back on sale?",
    "Can I bring a large backpack?",
    "Can I bring my dog to the concert?",
    "Is there parking at the venue?",
    "Will I get my money back if I cancel?",
    "What is the capital of France?",
]

for question in questions:
    result = answer_question(question, kb, llm)
    print("\nQ:", question)
    print("A:", result["answer"])
    print("Sources used:", len(result["sources"]))