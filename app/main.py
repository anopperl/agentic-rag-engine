from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.config import settings
from app.tools.registry import registry
from app.tools.bio_tools import gc_content, reverse_complement, parse_hgvs

from app.api.routes_tools import router as tools_router
from app.api.routes_agent import router as agent_router
from app.api.routes_health import router as health_router
from app.api.routes_chat import router as chat_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup section
    registry.register(
        name="reverse_complement",
        description="Return reverse complement of DNA sequence",
        handler=reverse_complement,
    )

    registry.register(
        name="gc_content",
        description="Return GC percentage",
        handler=gc_content,
    )

    registry.register(
        name="parse_hgvs",
        description="Parse HGVS string",
        handler=parse_hgvs,
    )

    print("Tools registered successfully")

    yield

    # Shutdown section
    print("App shutting down")

app = FastAPI(lifespan=lifespan)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(tools_router)
app.include_router(agent_router)
