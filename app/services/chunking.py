# app/services/chunking.py

from __future__ import annotations
from typing import List

def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> List[str]:
    """
    Safe character-based chunking.
    - chunk_size: approx characters per chunk
    - overlap: repeated chars between chunks
    """
    text = (text or "").strip()
    if not text:
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be > 0")
    if overlap < 0:
        raise ValueError("overlap must be >= 0")
    if overlap >= chunk_size:
        raise ValueError("overlap must be < chunk_size")

    chunks: List[str] = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # ✅ important: if we reached the end, stop
        if end == n:
            break

        # move forward safely
        start = max(end - overlap, start + 1)

    return chunks