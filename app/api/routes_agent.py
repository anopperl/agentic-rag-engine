from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.config import Settings, get_settings
from app.services.agent_loop import run_agent

router = APIRouter()


class AgentRequest(BaseModel):
    message: str


@router.post("/agent/chat")
async def agent_chat(req: AgentRequest, settings: Settings = Depends(get_settings)):
    response = await run_agent(req.message, settings)
    return {"reply": response}
