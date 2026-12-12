from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.db.base import Base
from app.db.session import engine
from app.main import app


def test_startup_creates_missing_tables():
    Base.metadata.drop_all(engine)

    with TestClient(app):
        pass

    tables = set(inspect(engine).get_table_names())
    assert {"users", "events", "bookings"} <= tables