from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.db.session import get_db
from app.services.vector_memory import ingest, search
from sqlalchemy import text
from app.core.config import Settings, get_settings
from app.services.vector_memory import ingest, search, ingest_doc

router = APIRouter()

class IngestDocRequest(BaseModel):
  text: str = Field(..., min_length=1)
  source: str | None = None
  chunk_size: int = 700
  overlap: int = 120

class IngestRequest(BaseModel):
    text: str = Field(..., min_length=1)
    source: str | None = None

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = 3
    threshold: float = 0.7
    source: str | None = None

@router.post("/memory/ingest")
def memory_ingest(req: IngestRequest, db=Depends(get_db)):
    data = ingest(db, req.text, req.source)
    return {"status": "stored", **data}

@router.post("/memory/search")
# def memory_search(req: SearchRequest, db=Depends(get_db), settings: Settings = Depends(get_settings)):
    # results = search(db, req.query, req.top_k, database_url=settings.database_url)
    # return {"results": results}
def memory_search(req: SearchRequest, db=Depends(get_db)):
    print("VECTOR SEARCH RUNNING", req.query, req.top_k)
    results = search(db, 
                     req.query,
                     top_k=req.top_k,
                     threshold=req.threshold,
                     source=req.source,
                     )
    return {"results": results}

@router.get("/memory/db-check")
def db_check(db=Depends(get_db)):
    row = db.execute(text("SELECT COUNT(*) FROM memory_chunks")).fetchone()
    return {"count": int(row[0])}


@router.post("/memory/ingest-doc")
def memory_ingest_doc(req: IngestDocRequest, db=Depends(get_db)):
  return ingest_doc(
    db,
    req.text,
    req.source,
    chunk_size=req.chunk_size,
    overlap=req.overlap
  )