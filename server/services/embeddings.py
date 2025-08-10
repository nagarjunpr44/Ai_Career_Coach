# server/services/embeddings.py
from __future__ import annotations
import os
from typing import List

from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer
from langchain_openai import OpenAIEmbeddings


class ResumeEmbeddings(Embeddings):
    """
    LangChain-compatible embeddings wrapper.

    Defaults:
      - Local (CPU-friendly): sentence-transformers "all-MiniLM-L6-v2"
      - Optional: OpenAI "text-embedding-3-small" when EMBEDDING_BACKEND=openai

    Set via .env:
      EMBEDDING_BACKEND=local|openai
      OPENAI_EMBED_MODEL=text-embedding-3-small  (optional override)
    """

    def __init__(self, backend: str | None = None):
        self.backend = (backend or os.getenv("EMBEDDING_BACKEND", "local")).lower()
        self._local_model: SentenceTransformer | None = None
        self._openai: OpenAIEmbeddings | None = None

    # ---- backend init helpers ----
    def _ensure_local(self):
        if self._local_model is None:
            # normalize embeddings so FAISS (inner product) approximates cosine
            self._local_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    def _ensure_openai(self):
        if self._openai is None:
            model = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
            self._openai = OpenAIEmbeddings(model=model)

    # ---- LangChain Embeddings API ----
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if self.backend == "openai":
            self._ensure_openai()
            return self._openai.embed_documents(texts)
        self._ensure_local()
        return self._local_model.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, text: str) -> List[float]:
        if self.backend == "openai":
            self._ensure_openai()
            return self._openai.embed_query(text)
        self._ensure_local()
        return self._local_model.encode([text], normalize_embeddings=True)[0].tolist()
