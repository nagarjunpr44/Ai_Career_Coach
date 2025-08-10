# server/services/coach.py
from __future__ import annotations
from typing import Dict, Any, Tuple, List
from langchain_community.vectorstores import FAISS
from langchain_core.messages import SystemMessage, HumanMessage
from .prompts import CAREER_COACH_TEMPLATE
from .llm import chat_complete
from .retriever import topk_with_scores, no_answer_heuristic, build_citations

def format_context_for_llm(pairs) -> str:
    lines = []
    for doc, score in pairs:
        cid = doc.metadata.get("chunk_id")
        lines.append(f"[C{cid}] {doc.page_content.strip()}")
    return "\n\n".join(lines)

def answer_with_rag(vs: FAISS, question: str, k: int = 5) -> Tuple[str, List[dict]]:
    pairs = topk_with_scores(vs, question, k=k)
    heuristic = no_answer_heuristic(pairs)
    cites = build_citations(pairs)

    sys = SystemMessage(content=CAREER_COACH_TEMPLATE)

    if heuristic["no_answer"]:
        # general guidance path
        human = HumanMessage(content=f"Question: {question}\n\nResume evidence: (no strong matches)")
        answer = chat_complete([sys, human], temperature=0.2)
        # Ensure it starts with the phrase (light touch if model forgot)
        if not answer.strip().lower().startswith("based on general best practices"):
            answer = "Based on general best practices: " + answer
        return answer, cites

    # grounded path with citations
    context = format_context_for_llm(pairs)
    human = HumanMessage(content=f"Question: {question}\n\nRelevant resume snippets:\n{context}")
    answer = chat_complete([sys, human], temperature=0.2)
    return answer, cites
