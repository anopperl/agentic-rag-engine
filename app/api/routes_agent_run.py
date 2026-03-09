from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.services.agent_brain import run_brain

router = APIRouter()


class AgentRunRequest(BaseModel):
    message: str = Field(..., min_length=1)
    top_k: int = 3
    threshold: float = 0.7
    source: str | None = None


@router.post("/agent/run")
async def agent_run(
    req: AgentRunRequest, settings: Settings = Depends(get_settings), db=Depends(get_db)
):
    result = await run_brain(
        message=req.message,
        settings=settings,
        db=db,
        top_k=req.top_k,
        threshold=req.threshold,
        source=req.source,
    )
    return result
