"""Chunk and embed the policy/FAQ corpus into a persistent Chroma collection."""
from __future__ import annotations

import sys
from pathlib import Path

import chromadb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agentic_rag.config import (  # noqa: E402
    CHROMA_COLLECTION,
    CHROMA_DIR,
    CORPUS_DIR,
    EMBEDDING_BACKEND,
)
from agentic_rag.embeddings import get_embedding_function  # noqa: E402

CHUNK_CHARS = 600
OVERLAP = 100


def chunk(text: str) -> list[str]:
    text = text.strip()
    if len(text) <= CHUNK_CHARS:
        return [text]
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + CHUNK_CHARS])
        start += CHUNK_CHARS - OVERLAP
    return out


def main() -> None:
    files = sorted(CORPUS_DIR.glob("*.md"))
    if not files:
        raise SystemExit(f"No corpus files in {CORPUS_DIR}")

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    # Fresh rebuild for a clean demo.
    try:
        client.delete_collection(CHROMA_COLLECTION)
    except Exception:  # noqa: BLE001 - collection may not exist yet
        pass
    col = client.create_collection(
        name=CHROMA_COLLECTION, embedding_function=get_embedding_function()
    )

    ids, docs, metas = [], [], []
    for f in files:
        for i, ch in enumerate(chunk(f.read_text(encoding="utf-8"))):
            ids.append(f"{f.stem}-{i}")
            docs.append(ch)
            metas.append({"source": f.name})

    col.add(ids=ids, documents=docs, metadatas=metas)
    print(f"Ingested {len(docs)} chunks from {len(files)} files "
          f"into '{CHROMA_COLLECTION}' (backend={EMBEDDING_BACKEND}).")


if __name__ == "__main__":
    main()
