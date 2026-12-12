import uuid

import pytest
from fastapi.testclient import TestClient

PASSWORD = "StrongPass123"


@pytest.fixture(scope="session")
def _create_tables():
    from app.db.base import Base
    from app.db.session import engine
    import app.models  # noqa: F401  (registers models on Base.metadata)

    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db_session(_create_tables):
    from sqlalchemy.orm import Session

    from app.db.session import engine

    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="session")
def client() -> TestClient:
    from app.main import app

    return TestClient(app)


@pytest.fixture
def password() -> str:
    return PASSWORD


@pytest.fixture
def unique_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


@pytest.fixture
def register_user(client, password):
    def _register(email: str, name: str = "Rahul Patel") -> None:
        response = client.post(
            "/api/auth/register",
            json={"name": name, "email": email, "password": password},
        )
        assert response.status_code == 201

    return _register


@pytest.fixture
def auth_headers(client, register_user, password):
    def _headers(email: str) -> dict:
        register_user(email)
        login = client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )
        assert login.status_code == 200
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    return _headers

@pytest.fixture
def unique_code() -> str:
    return f"EVT-{uuid.uuid4().hex[:10].upper()}"


@pytest.fixture
def admin_headers(auth_headers) -> dict:
    from sqlalchemy import update

    from app.db.session import SessionLocal
    from app.models.user import User

    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    headers = auth_headers(email)

    with SessionLocal() as session:
        session.execute(update(User).where(User.email == email).values(role="admin"))
        session.commit()

    return headers