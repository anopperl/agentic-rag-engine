# app/services/vector_memory.py

from __future__ import annotations
from typing import List, Dict, Optional

from sqlalchemy import text
from app.services.embeddings import embed_text
from app.db.models import MemoryChunk  # if you use ORM ingest
from app.services.chunking import chunk_text

def ingest(db, text_value: str, source: Optional[str] = None) -> Dict:
    emb = embed_text(text_value)

    row = MemoryChunk(text=text_value, source=source, embedding=emb)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "source": row.source}

def search(db, query: str, top_k: int = 3, threshold: float = 0.7) -> List[Dict]:
    qemb = embed_text(query)
    qemb_str = "[" + ",".join(str(x) for x in qemb) + "]"

    rows = db.execute(
        text(
            """
            SELECT id, text, source,
                   (embedding <=> CAST(:qemb AS vector)) AS distance
            FROM memory_chunks
            ORDER BY distance ASC
            LIMIT :top_k
            """
        ),
        {"qemb": qemb_str, "top_k": int(top_k)},
    ).fetchall()

    return [
        {"id": int(r[0]), "text": r[1], "source": r[2], "distance": float(r[3])}
        for r in rows if r[3] <= threshold
    ]

def ingest_doc(
    db,
    text_value: str,
    source: str | None = None,
    chunk_size: int = 700,
    overlap: int = 120,
):
    chunks = chunk_text(text_value, chunk_size=chunk_size, overlap=overlap)
    ids = []
    for i, c in enumerate(chunks, start=1):
        # store each chunk as its own row, include chunk index in source (optional)
        chunk_source = source
        if chunk_source:
            chunk_source = f"{source}#chunk{i}"
        data = ingest(db, c, chunk_source)
        ids.append(data["id"])
    return {"chunks": len(chunks), "ids": ids}

