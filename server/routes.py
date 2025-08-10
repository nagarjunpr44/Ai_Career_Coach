# server/routes.py
from __future__ import annotations
from flask import Blueprint, render_template, request, jsonify, current_app
import os
from werkzeug.utils import secure_filename

from .utils.logger import log
from .services.pdf_parser import parse_pdf_to_text
from .services.text_preprocess import clean_text, preview
from .services.chunking import chunk_text, save_chunks_jsonl
from .services.embeddings import ResumeEmbeddings
from .services.vectorstore import build_faiss_index, load_faiss_index
from .services.summarizer import summarize_resume
from .services.coach import answer_with_rag

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/health")
def health():
    return jsonify({"ok": True, "status": "healthy"})


@bp.post("/upload")
def upload():
    """
    Upload a PDF resume:
      - Save to data/uploads/
      - Parse + clean text
      - Chunk (token-aware)
      - Embed + build FAISS (persist to data/vectorstore/resume_index)
      - Generate a concise summary
    Returns a short summary + preview + basic stats.
    """
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "No file part in request"}), 400

    f = request.files["file"]
    if not f or f.filename == "":
        return jsonify({"ok": False, "error": "No file selected"}), 400

    if not f.filename.lower().endswith(".pdf"):
        return jsonify({"ok": False, "error": "Only PDF files are supported"}), 400

    filename = secure_filename(f.filename)
    save_path = os.path.join(current_app.config["UPLOAD_DIR"], filename)
    f.save(save_path)
    log(f"Uploaded: {save_path}")

    try:
        # Parse + clean
        raw = parse_pdf_to_text(save_path)
        cleaned = clean_text(raw)

        # Save cleaned text for debugging
        txt_path = os.path.splitext(save_path)[0] + ".txt"
        with open(txt_path, "w", encoding="utf-8") as out:
            out.write(cleaned)

        # Chunk (token-aware)
        docs = chunk_text(cleaned, source=filename, chunk_tokens=1200, chunk_overlap_tokens=120)
        chunk_count = len(docs)
        chunks_path = os.path.splitext(save_path)[0] + ".chunks.jsonl"
        save_chunks_jsonl(docs, chunks_path)

        # Build embeddings + FAISS
        embed_backend = os.getenv("EMBEDDING_BACKEND", "local")
        embedding = ResumeEmbeddings(embed_backend)

        vector_dir = os.path.join(current_app.config["VECTORSTORE_DIR"], "resume_index")
        vs = build_faiss_index(docs, embedding, vector_dir)
        log(f"Vector store built at: {vector_dir} with {chunk_count} chunks.")

        # Quick resume summary (shortened for UI)
        summary = summarize_resume(cleaned)
        summary_snippet = summary[:280] + ("…" if len(summary) > 280 else "")

        return jsonify({
            "ok": True,
            "filename": filename,
            "message": "Resume parsed, chunked, and indexed.",
            "summary": summary_snippet,
            "words": len(cleaned.split()),
            "chunks": chunk_count,
            "vectorstore_path": vector_dir,
            "preview": preview(cleaned, 420),
        })
    except Exception as e:
        log(f"Error during upload pipeline: {e}")
        return jsonify({"ok": False, "error": f"{e}"}), 500


@bp.post("/ask")
def ask():
    """
    Ask a question:
      - Load FAISS index
      - Retrieve top-k chunk matches with scores
      - If weak matches: switch to general best-practices guidance
      - Else: ground the answer in snippets and show sources
    """
    data = request.get_json(silent=True) or {}
    q = (data.get("question") or "").strip()
    if not q:
        return jsonify({"ok": False, "error": "Missing 'question'"}), 400

    vector_dir = os.path.join(current_app.config["VECTORSTORE_DIR"], "resume_index")
    try:
        embedding = ResumeEmbeddings(os.getenv("EMBEDDING_BACKEND", "local"))
        vs = load_faiss_index(vector_dir, embedding)
        if vs is None:
            return jsonify({"ok": False, "error": "Index not found. Please upload a resume first."}), 400

        answer, sources = answer_with_rag(vs, q, k=5)
        return jsonify({"ok": True, "answer": answer, "sources": sources})
    except Exception as e:
        log(f"/ask error: {e}")
        return jsonify({"ok": False, "error": f"{e}"}), 500
