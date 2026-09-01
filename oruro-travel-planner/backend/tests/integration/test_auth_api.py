"""Tests de integracion para los endpoints de autenticacion.
Requiere una base de datos PostgreSQL de pruebas (ver TEST_DATABASE_URL)."""
import pytest
from app import create_app
from app.infrastructure.db.database import db


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_register_and_login(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "turista@example.com", "password": "Password123", "full_name": "Ana Torres"},
    )
    assert resp.status_code == 201
    assert "access_token" in resp.get_json()

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "turista@example.com", "password": "Password123"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.get_json()


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "x@example.com", "password": "Password123", "full_name": "X"},
    )
    resp = client.post("/api/v1/auth/login", json={"email": "x@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_protected_route_requires_token(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401
