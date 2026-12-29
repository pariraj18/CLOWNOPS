import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

TEST_DB_PATH = BACKEND_DIR / 'test_clownops.db'
os.environ['DATABASE_URL'] = f'sqlite:///{TEST_DB_PATH.as_posix()}'
os.environ['SECRET_KEY'] = 'test-secret-key-for-pytest'

from app.core.config import get_settings

get_settings.cache_clear()

from app.database.session import Base, SessionLocal, engine
from app.main import create_app
from app.services.missions_seed import seed_missions_if_empty


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_missions_if_empty(db)
    finally:
        db.close()

    app = create_app()
    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)
