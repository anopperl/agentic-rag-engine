
from __future__ import annotations
from typing import List, Dict, Optional

import numpy as np
from sqlalchemy import select, text

from app.db.models import MemoryChunk, DIM

def _hash_embedding(s: str, dim: int = DIM) -> List[float]:
    v = np.zeros(dim, dtype=np.float32)
    for i, ch in enumerate(s.encode("utf-8")):
        v[i % dim] += (ch % 31) / 31.0
    norm = np.linalg.norm(v)
    if norm > 0:
        v = v / norm
    return v.astype(float).tolist()


def ingest(db, text_value: str, source: Optional[str] = None) -> Dict:
    emb = _hash_embedding(text_value)

    row = MemoryChunk(text=text_value, source=source, embedding=emb)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "source": row.source}

def search(db, query: str, top_k: int = 3) -> List[Dict]:
    """
    Note: pgvector's ivfflat index can return *zero* rows when created with a high
    `lists` value and the table has very little data (low recall / empty lists).
    For small tables we force an exact scan for deterministic results.
    """
    qemb = _hash_embedding(query)
    qemb_str = "[" + ",".join(str(x) for x in qemb) + "]"

    total = db.execute(text("SELECT COUNT(*) FROM memory_chunks")).scalar_one()

    if int(total) < 200:
        # Force the planner away from ivfflat for this transaction.
        db.execute(text("SET LOCAL enable_indexscan = off"))
        db.execute(text("SET LOCAL enable_bitmapscan = off"))
        db.execute(text("SET LOCAL enable_indexonlyscan = off"))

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
        for r in rows
    ]