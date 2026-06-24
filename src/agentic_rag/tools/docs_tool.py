"""Docs tool: RAG retrieval over the policy/FAQ corpus in Chroma."""
from __future__ import annotations

import chromadb

from ..config import CHROMA_COLLECTION, CHROMA_DIR, TOP_K
from ..embeddings import get_embedding_function
from ..safety import fence_documents


def _collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_collection(
        name=CHROMA_COLLECTION, embedding_function=get_embedding_function()
    )


def search_docs(query: str, k: int = TOP_K) -> dict:
    """Retrieve top-k chunks. Returns {ok, chunks:[{source,text,distance}], fenced}."""
    try:
        col = _collection()
    except Exception as e:  # noqa: BLE001
        return {"ok": False,
                "error": f"Doc index unavailable ({e}). Run: python scripts/ingest_docs.py"}

    res = col.query(query_texts=[query], n_results=k)
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0]

    chunks = [
        {"source": (m or {}).get("source", "unknown"), "text": d, "distance": dist}
        for d, m, dist in zip(docs, metas, dists)
    ]
    return {"ok": True, "chunks": chunks, "fenced": fence_documents(chunks)}


def summarize_result(result: dict) -> str:
    """Model-readable tool_result string with fenced (untrusted) documents."""
    if not result.get("ok"):
        return f"Docs tool error: {result.get('error', 'unknown error')}"
    sources = sorted({c["source"] for c in result["chunks"]})
    return f"Retrieved {len(result['chunks'])} chunks from: {sources}\n\n{result['fenced']}"
