# server/services/retriever.py
from __future__ import annotations
from typing import Dict, Any, List, Tuple

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

def topk_with_scores(vs: FAISS, query: str, k: int = 5) -> List[Tuple[Document, float]]:
    # LangChain FAISS returns similarity_search_with_score where score is inner product (higher is better)
    return vs.similarity_search_with_score(query, k=k)

def no_answer_heuristic(pairs: List[Tuple[Document, float]]) -> Dict[str, Any]:
    """
    Decide if we should fall back to general guidance.
    Heuristic: if top1 < 0.25 OR average of top2 < 0.30, treat as 'no strong match'.
    (Scores are ~cosine similarity when normalize_L2=True.)
    """
    if not pairs:
        return {"no_answer": True, "reason": "no_results"}
    scores = [s for _, s in pairs]
    top1 = scores[0]
    avg2 = sum(scores[:2]) / min(2, len(scores))
    return {
        "no_answer": (top1 < 0.25) or (avg2 < 0.30),
        "top1": top1,
        "avg2": avg2,
    }

def build_citations(pairs: List[Tuple[Document, float]], max_chars: int = 350) -> List[Dict[str, Any]]:
    cites = []
    for doc, score in pairs:
        txt = doc.page_content.strip().replace("\n", " ")
        if len(txt) > max_chars:
            txt = txt[:max_chars] + "…"
        cites.append({
            "chunk_id": doc.metadata.get("chunk_id"),
            "source": doc.metadata.get("source", "resume"),
            "score": round(float(score), 3),
            "snippet": txt,
        })
    return cites
