"""Tests des routes d'authentification : /auth/register, /auth/login, /auth/me."""
import pytest
from backend.tests.conftest import auth_headers


class TestRegister:
    def test_register_success(self, client):
        resp = client.post("/auth/register", json={
            "email": "new@test.com", "full_name": "New User", "password": "secure123"
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "new@test.com"
        assert data["role"] == "user"
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client, registered_user):
        resp = client.post("/auth/register", json={
            "email": "user@test.com", "full_name": "Another", "password": "password123"
        })
        assert resp.status_code == 409

    def test_register_weak_password_too_short(self, client):
        resp = client.post("/auth/register", json={
            "email": "x@test.com", "full_name": "X", "password": "abc"
        })
        assert resp.status_code == 422

    def test_register_password_no_digit(self, client):
        resp = client.post("/auth/register", json={
            "email": "x@test.com", "full_name": "X", "password": "nodigitshere"
        })
        assert resp.status_code == 422

    def test_register_invalid_email(self, client):
        resp = client.post("/auth/register", json={
            "email": "not-an-email", "full_name": "X", "password": "pass1234"
        })
        assert resp.status_code == 422

    def test_register_empty_name(self, client):
        resp = client.post("/auth/register", json={
            "email": "x@test.com", "full_name": "   ", "password": "pass1234"
        })
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, client, registered_user, user_payload):
        resp = client.post("/auth/login", json={
            "email": user_payload["email"], "password": user_payload["password"]
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, registered_user, user_payload):
        resp = client.post("/auth/login", json={
            "email": user_payload["email"], "password": "wrongpassword1"
        })
        assert resp.status_code == 401

    def test_login_unknown_email(self, client):
        resp = client.post("/auth/login", json={
            "email": "nobody@test.com", "password": "password123"
        })
        assert resp.status_code == 401

    def test_login_inactive_user(self, client, db, registered_user):
        from backend.models.user import User
        user = db.query(User).filter(User.email == "user@test.com").first()
        user.is_active = False
        db.commit()
        resp = client.post("/auth/login", json={"email": "user@test.com", "password": "password123"})
        assert resp.status_code == 401


class TestGetMe:
    def test_get_me_authenticated(self, client, user_token, registered_user):
        resp = client.get("/auth/me", headers=auth_headers(user_token))
        assert resp.status_code == 200
        assert resp.json()["email"] == "user@test.com"

    def test_get_me_no_token(self, client):
        resp = client.get("/auth/me")
        assert resp.status_code == 401

    def test_get_me_invalid_token(self, client):
        resp = client.get("/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401
