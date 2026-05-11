from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
CHROMA_DIR = ROOT / "memory" / "chroma_db"
COLLECTION = "seo_knowledge"

confidence_threshold = 0.7


class RetrievalResult(BaseModel):
    chunks: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    similarities: list[float] = Field(default_factory=list)
    sufficient: bool = False
    warning: Optional[str] = None


def retrieve_for_query(query: str, n_results: int = 5) -> RetrievalResult:
    """Query Chroma for SEO best-practice chunks (embedding distance → similarity)."""
    try:
        import chromadb
    except ImportError:
        return RetrievalResult(
            chunks=[],
            sources=[],
            similarities=[],
            sufficient=False,
            warning="chromadb_not_installed",
        )

    if not CHROMA_DIR.exists():
        return RetrievalResult(
            chunks=[],
            sources=[],
            similarities=[],
            sufficient=False,
            warning="chroma_not_initialized",
        )

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        coll = client.get_collection(COLLECTION)
    except Exception:
        return RetrievalResult(
            chunks=[],
            sources=[],
            similarities=[],
            sufficient=False,
            warning="collection_missing_run_ingest",
        )

    res = coll.query(query_texts=[query], n_results=n_results)
    docs = (res.get("documents") or [[]])[0] or []
    metas = (res.get("metadatas") or [[]])[0] or []
    dists = (res.get("distances") or [[]])[0] or []

    similarities: list[float] = []
    for dist in dists:
        try:
            similarities.append(max(0.0, 1.0 - float(dist) / 2.0))
        except Exception:
            similarities.append(0.0)

    sources = [str(m.get("source", "")) for m in metas]
    max_sim = max(similarities) if similarities else 0.0
    sufficient = max_sim >= confidence_threshold
    warning = None if sufficient else f"max_similarity_{max_sim:.2f}_below_{confidence_threshold}"

    return RetrievalResult(
        chunks=list(docs),
        sources=sources,
        similarities=similarities,
        sufficient=sufficient,
        warning=warning,
    )
