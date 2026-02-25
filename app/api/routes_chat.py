from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.core.config import Settings, get_settings
router = APIRouter()

class ChatRequest(BaseModel):
  message: str

@router.post("/chat")
def chat(req: ChatRequest, settings: Settings = Depends(get_settings)):
  return {
    "reply": "dummy",
    "echo": req.message,
    "api_key_loaded": bool(settings.openai_api_key)
  }

