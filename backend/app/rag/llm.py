import os
import logging

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

log = logging.getLogger("uvicorn.error")

DEFAULT_MODEL = "openai/gpt-oss-120b"


class LLMUnavailable(Exception):
    pass


def make_groq_llm():
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None

    client = Groq(api_key=api_key)
    model = os.environ.get("GROQ_MODEL", DEFAULT_MODEL)

    def llm(prompt: str) -> str:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=1000,
            )
        except Exception as error:
            log.error("Assistant failed with model %s: %s", model, error)
            raise LLMUnavailable(str(error)) from error
        return (response.choices[0].message.content or "").strip()

    return llm