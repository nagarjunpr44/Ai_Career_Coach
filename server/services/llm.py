# server/services/llm.py
from __future__ import annotations
import os
from typing import List, Dict, Any

from langchain_openai import ChatOpenAI

def get_chat(temperature: float = 0.2):
    primary = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")
    fallback = os.getenv("OPENAI_FALLBACK_MODEL", "gpt-3.5-turbo")
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    # Primary client
    llm_primary = ChatOpenAI(model=primary, temperature=temperature, api_key=api_key)
    # Fallback client
    llm_fallback = ChatOpenAI(model=fallback, temperature=temperature, api_key=api_key)
    return llm_primary, llm_fallback

def chat_complete(messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
    llm_primary, llm_fallback = get_chat(temperature)
    try:
        return llm_primary.invoke(messages).content
    except Exception:
        # graceful fallback
        return llm_fallback.invoke(messages).content
