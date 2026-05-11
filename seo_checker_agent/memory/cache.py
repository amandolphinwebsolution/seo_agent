from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_PATH = ROOT / "memory" / ".embedding_cache.json"


def _load() -> dict:
    if not CACHE_PATH.exists():
        return {}
    try:
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(data: dict) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(data, indent=0), encoding="utf-8")


def cache_key_for_chunk(source: str, chunk_index: int, text: str) -> str:
    h = hashlib.sha256(f"{source}:{chunk_index}:{text}".encode("utf-8")).hexdigest()
    return h


def get_cached_embedding(key: str) -> list[float] | None:
    return _load().get(key)


def set_cached_embedding(key: str, embedding: list[float]) -> None:
    data = _load()
    data[key] = embedding
    _save(data)
