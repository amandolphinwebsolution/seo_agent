from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "memory" / "seo_docs"
CHROMA_DIR = ROOT / "memory" / "chroma_db"
COLLECTION = "seo_knowledge"

CHUNK_SIZE = 300
OVERLAP = 60


def _chunk_text(text: str) -> list[tuple[int, str]]:
    chunks: list[tuple[int, str]] = []
    i = 0
    idx = 0
    t = text.strip()
    while i < len(t):
        piece = t[i : i + CHUNK_SIZE]
        if not piece:
            break
        chunks.append((idx, piece))
        idx += 1
        i += CHUNK_SIZE - OVERLAP
    return chunks


def ensure_collection_ingested(force: bool = False) -> None:
    import chromadb

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    if not force:
        try:
            coll = client.get_collection(COLLECTION)
            if coll.count() > 0:
                return
        except Exception:
            pass

    try:
        client.delete_collection(COLLECTION)
    except Exception:
        pass

    coll = client.create_collection(COLLECTION)

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []

    for path in sorted(DOCS_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8", errors="replace")
        source = path.name
        for chunk_index, chunk in _chunk_text(text):
            _id = f"{source}:{chunk_index}"
            ids.append(_id)
            documents.append(chunk)
            metadatas.append(
                {
                    "source": source,
                    "chunk_index": chunk_index,
                    "char_count": len(chunk),
                }
            )

    if documents:
        coll.add(ids=ids, documents=documents, metadatas=metadatas)
