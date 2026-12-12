import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.api.dependencies import require_admin
from app.api.error_handlers import register_exception_handlers
from app.core.security import create_access_token
from app.db.session import SessionLocal
from app.models.user import User


@pytest.fixture(scope="module")
def admin_client() -> TestClient:
    test_app = FastAPI()
    register_exception_handlers(test_app)

    @test_app.get("/admin-only")
    def admin_only(user: User = Depends(require_admin)):
        return {"id": user.id, "role": user.role}

    return TestClient(test_app)


def set_role(email: str, role: str) -> None:
    with SessionLocal() as session:
        session.execute(update(User).where(User.email == email).values(role=role))
        session.commit()


def test_admin_user_is_allowed(admin_client, unique_email, auth_headers):
    headers = auth_headers(unique_email)
    set_role(unique_email, "admin")

    response = admin_client.get("/admin-only", headers=headers)

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_ordinary_user_gets_403(admin_client, unique_email, auth_headers):
    headers = auth_headers(unique_email)

    response = admin_client.get("/admin-only", headers=headers)

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin privileges required"}


def test_missing_token_gets_401(admin_client):
    response = admin_client.get("/admin-only")

    assert response.status_code == 401


def test_demoted_admin_loses_access_with_old_token(
    admin_client, unique_email, auth_headers
):
    headers = auth_headers(unique_email)
    set_role(unique_email, "admin")
    assert admin_client.get("/admin-only", headers=headers).status_code == 200

    set_role(unique_email, "user")

    assert admin_client.get("/admin-only", headers=headers).status_code == 403


def test_token_claiming_admin_for_ordinary_user_gets_403(
    admin_client, client, unique_email, password
):
    created = client.post(
        "/api/auth/register",
        json={"name": "Rahul Patel", "email": unique_email, "password": password},
    )
    assert created.status_code == 201
    forged = create_access_token(user_id=created.json()["id"], role="admin")

    response = admin_client.get(
        "/admin-only", headers={"Authorization": f"Bearer {forged}"}
    )

    assert response.status_code == 403