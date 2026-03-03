# Agentic RAG Engine — FastAPI + LLM + RAG

A small **agentic AI** practice project: **FastAPI** backend with an **LLM-powered agent** with **tool use** and **vector memory (RAG)**. The agent can run bio-informatics tools (GC content, reverse complement, HGVS parsing) and answer questions from ingested documents using semantic search.

## About this project

There’s **no product or business use case** here — I built this purely to **learn agentic AI** (LLM agents, tool use, RAG). No strong product logic; just a hands-on project to practice the stack.

It demonstrates:

- **FastAPI** — REST APIs, dependency injection, lifespan, Pydantic validation  
- **LLM agents** — tool selection by LLM, argument parsing, schema-driven validation  
- **RAG** — embeddings (sentence-transformers), pgvector, semantic search, context-augmented answers  
- **PostgreSQL + pgvector** — storing and querying vector embeddings  

The design and implementation are my own; it is not a tutorial copy or fork. I use this repo as a portfolio piece to show what I built while learning.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| API | FastAPI |
| LLM | OpenAI-compatible API (e.g. Groq, OpenAI) |
| Validation | Pydantic |
| Database | PostgreSQL + **pgvector** |
| ORM | SQLAlchemy 2.0 |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2, 384-dim) |

---

## Features

- **Health** — Basic liveness/readiness.
- **Chat** — Simple LLM chat (no tools).
- **Agent chat** — LLM decides which tool to call and with what arguments; tools are validated via Pydantic schemas.
- **Tools** — Registry of callable tools: `gc_content`, `reverse_complement`, `parse_hgvs` (DNA / HGVS).
- **Memory (RAG)** — Ingest text → embed → store in pgvector; search by semantic similarity.
- **Ask-docs** — Question → vector search → top chunks as context → LLM answers using only that context.

---

## Project Structure

```
app/
├── api/           # Route modules
│   ├── routes_health.py
│   ├── routes_chat.py
│   ├── routes_tools.py
│   ├── routes_agent.py
│   ├── routes_memory.py
│   └── routes_docs_agent.py
├── core/           # Config (Settings from .env)
├── db/             # Session, models (MemoryChunk with vector embedding)
├── schemas/        # Pydantic models for tool args
├── services/       # LLM client, agent loop, vector memory, embeddings
└── tools/          # Bio tools + registry
```

---

## Prerequisites

- **Python 3.10+**
- **PostgreSQL** with **pgvector** (e.g. Docker: `pgvector/pgvector:pg16`)
- **LLM API key** (Groq, OpenAI, or any OpenAI-compatible endpoint)

---

## Setup

### 1. Clone and virtual environment

```bash
git clone <repo-url>
cd agentic-rag-engine
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. PostgreSQL + pgvector

```bash
docker run --name agent-pgvector \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=agentdb \
  -p 5432:5432 \
  -d pgvector/pgvector:pg16
```

Create extension and table (in `psql` or any client):

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS memory_chunks (
  id BIGSERIAL PRIMARY KEY,
  text TEXT NOT NULL,
  source TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  embedding vector(384) NOT NULL
);
```

### 3. Environment

Create `.env` in the project root:

```env
API_KEY=your_llm_api_key
MODEL=llama-3.1-8b-instant
BASE_URL=https://api.groq.com/openai/v1
DATABASE_URL=postgresql+psycopg://<user>:<password>@localhost:5432/<db_name>
```

### 4. Run the app

```bash
uvicorn app.main:app --reload --port 8000
```

API docs: **http://127.0.0.1:8000/docs**

---

## API Overview

| Method | Endpoint | Description |
|--------|----------|--------------|
| GET | `/health` | Health check |
| POST | `/chat` | Simple chat (no tools) |
| POST | `/agent/chat` | Agent: LLM picks tool + args, runs tool, returns reply |
| GET | `/tools` | List registered tools and their schemas |
| POST | `/tools/{name}/invoke` | Invoke a tool by name with `{"args": {...}}` |
| POST | `/memory/ingest` | Ingest text (optional source); stored with embedding |
| POST | `/memory/search` | Semantic search; returns top_k chunks with distance |
| GET | `/memory/db-check` | Row count in `memory_chunks` |
| POST | `/agent/ask-docs` | RAG: search memory → LLM answer from context |

### Example: Ingest and ask

```bash
# Ingest a fact
curl -X POST http://127.0.0.1:8000/memory/ingest \
  -H "Content-Type: application/json" \
  -d '{"text":"BRCA1 is a tumor suppressor gene involved in DNA repair.","source":"notes"}'

# Ask a question (RAG)
curl -X POST http://127.0.0.1:8000/agent/ask-docs \
  -H "Content-Type: application/json" \
  -d '{"question":"BRCA1 kya karta hai?","top_k":3}'
```

### Example: Agent with tools

```bash
curl -X POST http://127.0.0.1:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"ATGC ka GC content batao"}'
```

---

## What to add (for a stronger profile / deeper impression)

- **Tests** — `tests/` with pytest: unit tests for `bio_tools` (gc_content, reverse_complement, parse_hgvs), and API tests for `/memory/ingest`, `/memory/search`, `/agent/ask-docs` using FastAPI `TestClient`. Mention in README: “Run tests: `pytest`.”
- **CI** — GitHub Actions workflow that runs `pytest` and optionally `ruff`/`black` on push/PR. README badge: “Tests passing.”
- **Architecture / flow** — One short diagram (e.g. Mermaid in README): User → FastAPI → Agent loop vs Ask-docs (RAG) flow; where tools and vector memory fit.
- **Design choices** — One subsection: why pgvector, why tool registry + Pydantic, why separate `/agent/chat` vs `/agent/ask-docs`. Shows you think about trade-offs.
- **Run with Docker Compose** — Single `docker-compose up` that starts Postgres+pgvector and the app (or a “run locally” script). Recruiters can run it in one command.
- **Security / env** — Note: “Never commit `.env`; use `.env.example` with placeholder values.” Optional: rate limiting or API key middleware.
- **Performance / scale** — One line each: e.g. “Embeddings cached via `@lru_cache`,” “For large tables, consider ivfflat/HNSW index and tuning.”

---

## License

MIT — see `LICENSE`.