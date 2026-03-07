import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.core.config import settings
from app.tools.registry import registry
from app.tools.bio_tools import gc_content, reverse_complement, parse_hgvs
from app.schemas.tools import GcContentArgs, ReverseComplementArgs, ParseHgvsArgs

from app.api.routes_tools import router as tools_router
from app.api.routes_agent import router as agent_router
from app.api.routes_health import router as health_router
from app.api.routes_chat import router as chat_router
from app.api.routes_memory import router as memory_router
from app.api.routes_docs_agent import router as docs_agent_router
from app.api.routes_agent_run import router as agent_run_router

from app.db.session import init_db


# Logging config
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Registering tools...")

    registry.register(
        name="gc_content",
        description="Return GC percentage of a DNA sequence",
        handler=gc_content,
        args_model=GcContentArgs,
    )

    registry.register(
        name="reverse_complement",
        description="Return reverse complement of a DNA sequence",
        handler=reverse_complement,
        args_model=ReverseComplementArgs,
    )

    registry.register(
        name="parse_hgvs",
        description="Parse HGVS string into simple parts",
        handler=parse_hgvs,
        args_model=ParseHgvsArgs,
    )

    logger.info("Tools registered successfully")

    init_db(settings)

    yield

    logger.info("App shutting down")


app = FastAPI(lifespan=lifespan)

app.include_router(health_router)
app.include_router(chat_router)
app.include_router(tools_router)
app.include_router(agent_router)
app.include_router(memory_router)
app.include_router(docs_agent_router)
app.include_router(agent_run_router)