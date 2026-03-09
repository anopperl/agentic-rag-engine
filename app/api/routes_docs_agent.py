from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.services.llm import get_llm_client
from app.services.vector_memory import search

router = APIRouter()


class AskDocsRequest(BaseModel):
    question: str = Field(..., min_length=1)
    top_k: int = 3
    threshold: float = 0.7
    source: str | None = None


@router.post("/agent/ask-docs")
def ask_docs(
    req: AskDocsRequest, settings: Settings = Depends(get_settings), db=Depends(get_db)
):
    client = get_llm_client(settings)
    hits = search(
        db,
        req.question,
        top_k=req.top_k,
        threshold=req.threshold,
        source=req.source,
    )
    if not hits:
        return {"reply": "DB memory me kuch nahi mila.", "sources": []}

    # context = "\n\n".join([f"[{h['id']}] {h.get('source')}\n{h['text']}" for h in hits])
    context_blocks = []
    for h in hits:
        context_blocks.append(
            f"[source={h.get('source')}, id={h['id']}, dist={h['distance']:.4f}]\n{h['text']}"
        )

    context = "\n\n---\n\n".join(context_blocks)
    resp = client.chat.completions.create(
        model=settings.model,
        messages=[
            {
                "role": "system",
                "content": "Answer ONLY using the provided CONTEXT. If not present, say you don't know.",
            },
            {"role": "system", "content": f"CONTEXT:\n{context}"},
            {"role": "user", "content": req.question},
        ],
        temperature=0.2,
    )

    return {
        "reply": resp.choices[0].message.content or "",
        "sources": [
            {"id": h["id"], "source": h.get("source"), "distance": h["distance"]}
            for h in hits
        ],
    }
