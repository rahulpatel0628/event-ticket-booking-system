import pytest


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