"""Central config: env loading, model IDs, and filesystem paths."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Project layout
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
DB_PATH = DATA_DIR / "demo.db"
CHROMA_DIR = DATA_DIR / "chroma"
CHROMA_COLLECTION = "policy_faq"

# Models (overridable via .env)
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "claude-haiku-4-5")
SYNTHESIS_MODEL = os.getenv("SYNTHESIS_MODEL", "claude-sonnet-4-6")

# Backends
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "local").lower()
WEB_SEARCH_BACKEND = os.getenv("WEB_SEARCH_BACKEND", "stub").lower()

# Retrieval
TOP_K = 4
SQL_ROW_LIMIT = 100


def require_api_key() -> str:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and fill it in."
        )
    return key
