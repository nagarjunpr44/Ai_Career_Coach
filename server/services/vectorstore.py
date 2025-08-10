# server/services/vectorstore.py
from __future__ import annotations
import os
from typing import List, Optional

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings


def build_faiss_index(docs: List[Document], embedding: Embeddings, persist_dir: str) -> FAISS:
    """
    Build a FAISS index from documents and persist it to `persist_dir`.
    Uses normalize_L2=True so inner product behaves like cosine similarity.
    """
    os.makedirs(persist_dir, exist_ok=True)
    vs = FAISS.from_documents(docs, embedding=embedding, normalize_L2=True)
    vs.save_local(persist_dir)
    return vs


def load_faiss_index(persist_dir: str, embedding: Embeddings) -> Optional[FAISS]:
    """
    Load a FAISS index from `persist_dir`. Returns None if it doesn't exist or fails to load.
    """
    if not os.path.isdir(persist_dir):
        return None
    try:
        return FAISS.load_local(
            persist_dir,
            embeddings=embedding,
            allow_dangerous_deserialization=True,  # required for FAISS save/load
        )
    except Exception:
        return None
