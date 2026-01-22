import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.core.database import engine
from app.routers import abastecimentos

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager - migrations are handled by Alembic"""
    logger.info("🚀 Aplicação iniciada - schema gerenciado por Alembic")
    yield
    logger.info("🛑 Aplicação finalizada")


app = FastAPI(
    title="Sistema de Abastecimento V-Lab",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(abastecimentos.router, prefix="/api/v1", tags=["abastecimentos"])


@app.get("/")
async def root():
    return {"message": "Sistema de Abastecimento V-Lab API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint para monitoramento"""
    db_status = "ok"
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    status = "healthy" if db_status == "ok" else "degraded"
    return {
        "status": status,
        "service": "abastecimento-api",
        "version": "1.0.0",
        "database": db_status,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
