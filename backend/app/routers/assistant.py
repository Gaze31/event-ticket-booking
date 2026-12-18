from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth import get_current_user
from app.models import User
from app.rag.answer import answer_question
from app.rag.chunker import split_into_chunks
from app.rag.knowledge_base import KnowledgeBase
from app.rag.llm import LLMUnavailable, make_groq_llm

router = APIRouter(prefix="/api/assistant", tags=["assistant"])

POLICY_FILE = Path(__file__).resolve().parents[2] / "data" / "policies.md"


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=300)


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


@lru_cache(maxsize=1)
def get_knowledge_base() -> KnowledgeBase:
    chunks = split_into_chunks(POLICY_FILE.read_text())
    return KnowledgeBase(chunks)


def get_llm():
    llm = make_groq_llm()
    if llm is None:

        def not_configured(prompt: str) -> str:
            raise LLMUnavailable("GROQ_API_KEY is not set")

        return not_configured
    return llm


@router.post("/ask", response_model=AskResponse)
def ask(
    payload: AskRequest,
    kb: KnowledgeBase = Depends(get_knowledge_base),
    llm=Depends(get_llm),
    current_user: User = Depends(get_current_user),
):
    try:
        return answer_question(payload.question, kb, llm)
    except LLMUnavailable:
        raise HTTPException(
            status_code=503, detail="The assistant is not available right now"
        )