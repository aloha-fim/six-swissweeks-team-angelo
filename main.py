from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .routers import chat, clients, events, kpis, recommendations


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on boot if they don't exist. For real migrations, swap in Alembic.
    await init_db()
    yield


app = FastAPI(
    title="AURA Backend",
    version="1.0.0",
    description="FastAPI + PostgreSQL backend for the AURA relationship-manager workspace.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# All app routes live under /api to match the frontend's fetch base + the
# DefaultChatTransport({ api: "/api/chat" }) used by copilot.tsx.
for r in (clients.router, recommendations.router, events.router, kpis.router, chat.router):
    app.include_router(r, prefix="/api")


@app.get("/health", tags=["meta"])
async def health():
    return {"status": "ok"}
