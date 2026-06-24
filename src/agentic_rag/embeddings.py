"""Embedding-backend factory: local (default) | voyage | openai.

Both ingest and query paths call get_embedding_function() so the index and the
queries always use the same backend.
"""
from __future__ import annotations

import os

from .config import EMBEDDING_BACKEND

LOCAL_MODEL = "all-MiniLM-L6-v2"


def get_embedding_function(backend: str | None = None):
    """Return a Chroma embedding_function for the configured backend."""
    backend = (backend or EMBEDDING_BACKEND).lower()
    from chromadb.utils import embedding_functions  # local import; heavy

    if backend == "local":
        return embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=LOCAL_MODEL
        )

    if backend == "voyage":
        key = os.getenv("VOYAGE_API_KEY")
        if not key:
            raise RuntimeError("EMBEDDING_BACKEND=voyage requires VOYAGE_API_KEY.")
        return embedding_functions.VoyageAIEmbeddingFunction(
            api_key=key, model_name="voyage-3"
        )

    if backend == "openai":
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("EMBEDDING_BACKEND=openai requires OPENAI_API_KEY.")
        return embedding_functions.OpenAIEmbeddingFunction(
            api_key=key, model_name="text-embedding-3-small"
        )

    raise ValueError(
        f"Unknown EMBEDDING_BACKEND={backend!r} (expected local|voyage|openai)."
    )
