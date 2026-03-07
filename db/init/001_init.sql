CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS memory_chunks (
  id BIGSERIAL PRIMARY KEY,
  text TEXT NOT NULL,
  source TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  embedding vector(384) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_memory_chunks_embedding
ON memory_chunks
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 10);