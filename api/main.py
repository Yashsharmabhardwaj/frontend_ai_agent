import os
import logging

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import generate_router, chat_router, preview_router

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# Suppress noisy health check logs
class HealthCheckFilter(logging.Filter):
    def filter(self, record):
        return "/health" not in record.getMessage()

logging.getLogger("uvicorn.access").addFilter(HealthCheckFilter())

app = FastAPI(
    title="Frontend AI Agent",
    description="AI-powered frontend code generation with live preview",
    version="1.0.0",
)

# CORS
cors_origins = os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(generate_router, tags=["generate"])
app.include_router(chat_router, tags=["chat"])
app.include_router(preview_router, tags=["preview"])


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "service": "frontend-ai-agent"}
