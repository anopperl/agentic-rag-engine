from fastapi import FastAPI
from config import settings
app = FastAPI()


@app.get("/health")
def health():
    return {
        "status": "ok",
        "api_key_loaded": settings.openai_api_key != ""
    }
