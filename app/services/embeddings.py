
from __future__ import annotations
from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"  # 384 dim

@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    # cache so it loads only once
    return SentenceTransformer(MODEL_NAME)

def embed_text(text: str) -> List[float]:
    model = get_embedder()
    vec = model.encode(text, normalize_embeddings=True)  # cosine-friendly
    return vec.astype(float).tolist()