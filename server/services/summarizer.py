# server/services/summarizer.py
from __future__ import annotations
from typing import Optional
from langchain_core.messages import HumanMessage, SystemMessage
from .prompts import RESUME_SUMMARY_TEMPLATE
from .llm import chat_complete

def summarize_resume(text: str, target_role: Optional[str] = None) -> str:
    role_hint = f"Target role (if given): {target_role}" if target_role else "No specific target role provided."
    sys = SystemMessage(content=RESUME_SUMMARY_TEMPLATE)
    human = HumanMessage(content=f"{role_hint}\n\nResume Text:\n{text[:8000]}")  # keep context reasonable
    return chat_complete([sys, human], temperature=0.2)
