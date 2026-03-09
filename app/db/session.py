from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings

_engine = None
_SessionLocal = None


def init_db(settings: Settings) -> None:
    global _engine, _SessionLocal
    _engine = create_engine(settings.database_url, pool_pre_ping=True)
    _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


def get_db():
    if _SessionLocal is None:
        raise RuntimeError("DB not initialized. Call init_db() in lifespan.")
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()
