from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import events, leaderboard, rounds
from app.core.config import get_settings
from app.database.session import Base, SessionLocal, engine
from app.services.missions_seed import seed_missions_if_empty
from app.websocket import routes as ws_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure schema exists for local/dev setups and seed default missions once
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_missions_if_empty(db)
    finally:
        db.close()
    yield
    from app.services.round_service import _round_timer_tasks, cancel_round_timer

    for rid in list(_round_timer_tasks.keys()):
        cancel_round_timer(rid)


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title='CLOWNOPS API',
        description='Less work. More chaos. Zero chill. Multiplayer workplace party game backend.',
        version='1.0.0',
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=['*'],
        allow_headers=['*'],
    )

    @app.get('/health', tags=['system'])
    def health_check():
        return {'status': 'ok', 'service': 'clownops-api', 'env': settings.APP_ENV}

    app.include_router(events.router)
    app.include_router(rounds.router)
    app.include_router(leaderboard.router)
    app.include_router(ws_routes.router)
    return app


app = create_app()
