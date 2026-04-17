from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from .config import config
from .api.routes.chat import router as chat
from .api.routes.generate import router as generate
from .api.routes.config import router as config_router
from .api.routes.session import router as session
from .api.routes.review import router as review
from .storage.db_manager import DbManager
from .storage.migrations import Migrations
from .utils.vram_monitor import VramMonitor

logger = logging.getLogger(__name__)

app = FastAPI(
    title="LocalScript API",
    description="Local AI Agent for Lua code generation",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat, prefix="/api/chat", tags=["chat"])
app.include_router(generate, prefix="/api/generate", tags=["generate"])
app.include_router(config_router, prefix="/api/config", tags=["config"])
app.include_router(session, prefix="/api/session", tags=["session"])
app.include_router(review, prefix="/api/review", tags=["review"])

_rag_initialized = False


@app.on_event("startup")
async def startup():
    logger.info("Starting LocalScript API...")
    
    db_manager = DbManager(config.DATABASE_PATH)
    migrations = Migrations(db_manager)
    migrations.run()
    
    logger.info("Database initialized")
    logger.info("Application ready")


@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down LocalScript API...")


@app.get("/")
async def root():
    return {"status": "ok", "message": "LocalScript API"}


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "rag_initialized": False
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)