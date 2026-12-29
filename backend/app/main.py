
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import events, leaderboard, rounds
from app.core.config import get_settings
from app.database.session import Base, SessionLocal, engine
from app.services.missions_seed import seed_missions_if_empty
from app.websocket import routes as ws_routes


FRONTEND_DIST = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_missions_if_empty(db)
    finally:
        db.close()

    yield

    from app.services.round_service import (
        _round_timer_tasks,
        cancel_round_timer,
    )

    for rid in list(_round_timer_tasks.keys()):
        cancel_round_timer(rid)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="CLOWNOPS API",
        description=(
            "Less work. More chaos. Zero chill. "
            "Multiplayer workplace party game backend."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["system"])
    def health_check():
        return {
            "status": "ok",
            "service": "clownops-api",
            "env": settings.APP_ENV,
        }

    app.include_router(events.router)
    app.include_router(rounds.router)
    app.include_router(leaderboard.router)
    app.include_router(ws_routes.router)

    # Serve Vite assets
    assets_dir = FRONTEND_DIST / "assets"

    if assets_dir.exists():
        app.mount(
            "/assets",
            StaticFiles(directory=str(assets_dir)),
            name="assets",
        )

    # Serve React frontend and support React Router routes
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_frontend(full_path: str):
        if not FRONTEND_DIST.exists():
            return {"detail": "Frontend build not found"}

        requested_file = (FRONTEND_DIST / full_path).resolve()

        if (
            requested_file.is_relative_to(FRONTEND_DIST.resolve())
            and requested_file.is_file()
        ):
            return FileResponse(requested_file)

        return FileResponse(FRONTEND_DIST / "index.html")

    return app


app = create_app()
