from langchain_groq import ChatGroq
from app.config import settings
import functools

@functools.lru_cache(maxsize=1)
def get_llm(streaming: bool = False):
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.7,
        max_tokens=1024
    )