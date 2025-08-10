# server/services/chunking.py
from __future__ import annotations
from typing import List, Optional
import json
import os

import tiktoken
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

_ENCODER = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    if not text:
        return 0
    try:
        return len(_ENCODER.encode(text))
    except Exception:
        return max(1, len(text.split()))

def build_text_splitter(
    chunk_tokens: int = 1200,
    chunk_overlap_tokens: int = 120,
) -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=chunk_tokens,
        chunk_overlap=chunk_overlap_tokens,
        separators=[
            "\n\n### ", "\n\n## ", "\n\n# ",
            "\n\n",
            "\n• ", "\n- ", "\n* ",
            ". ",
            " ",
            ""
        ],
    )

def chunk_text(
    text: str,
    source: Optional[str] = None,
    chunk_tokens: int = 1200,
    chunk_overlap_tokens: int = 120,
) -> List[Document]:
    if not text:
        return []
    splitter = build_text_splitter(chunk_tokens, chunk_overlap_tokens)
    splits = splitter.split_text(text)
    docs: List[Document] = []
    for i, chunk in enumerate(splits):
        docs.append(
            Document(
                page_content=chunk.strip(),
                metadata={"source": source or "resume", "chunk_id": i, "tokens": count_tokens(chunk)},
            )
        )
    return docs

def save_chunks_jsonl(docs: List[Document], out_path: str) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps({"text": d.page_content, "metadata": d.metadata}, ensure_ascii=False) + "\n")
