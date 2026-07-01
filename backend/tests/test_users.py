"""Tests des routes utilisateurs : liste, détail, modification de rôle, désactivation."""
import pytest
from backend.tests.conftest import auth_headers


class TestListUsers:
    def test_admin_can_list_users(self, client, admin_token, registered_user):
        resp = client.get("/users/", headers=auth_headers(admin_token))
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
        assert len(resp.json()) >= 1

    def test_user_cannot_list_all_users(self, client, user_token):
        resp = client.get("/users/", headers=auth_headers(user_token))
        assert resp.status_code == 403

    def test_no_auth_cannot_list_users(self, client):
        resp = client.get("/users/")
        assert resp.status_code == 401


class TestGetUser:
    def test_user_can_get_own_profile(self, client, user_token, registered_user):
        resp = client.get(f"/users/{registered_user['id']}", headers=auth_headers(user_token))
        assert resp.status_code == 200
        assert resp.json()["email"] == "user@test.com"

    def test_user_cannot_get_other_profile(self, client, user_token, registered_admin):
        resp = client.get(f"/users/{registered_admin['id']}", headers=auth_headers(user_token))
        assert resp.status_code == 403

    def test_admin_can_get_any_profile(self, client, admin_token, registered_user):
        resp = client.get(f"/users/{registered_user['id']}", headers=auth_headers(admin_token))
        assert resp.status_code == 200

    def test_user_not_found(self, client, admin_token):
        resp = client.get("/users/99999", headers=auth_headers(admin_token))
        assert resp.status_code == 404


class TestUpdateUser:
    def test_admin_can_change_role(self, client, admin_token, registered_user):
        resp = client.patch(
            f"/users/{registered_user['id']}",
            json={"role": "admin"},
            headers=auth_headers(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["role"] == "admin"

    def test_admin_can_change_name(self, client, admin_token, registered_user):
        resp = client.patch(
            f"/users/{registered_user['id']}",
            json={"full_name": "Nouveau Nom"},
            headers=auth_headers(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Nouveau Nom"

    def test_user_cannot_update_others(self, client, user_token, registered_admin):
        resp = client.patch(
            f"/users/{registered_admin['id']}",
            json={"full_name": "Hack"},
            headers=auth_headers(user_token),
        )
        assert resp.status_code == 403

    def test_update_nonexistent_user(self, client, admin_token):
        resp = client.patch("/users/99999", json={"full_name": "Fantôme"},
                            headers=auth_headers(admin_token))
        assert resp.status_code == 404

    def test_deactivate_nonexistent_user(self, client, admin_token):
        resp = client.delete("/users/99999", headers=auth_headers(admin_token))
        assert resp.status_code == 404


class TestDeactivateUser:
    def test_admin_can_deactivate_user(self, client, admin_token, registered_user):
        resp = client.delete(f"/users/{registered_user['id']}", headers=auth_headers(admin_token))
        assert resp.status_code == 204

    def test_admin_cannot_deactivate_self(self, client, admin_token, registered_admin):
        resp = client.delete(f"/users/{registered_admin['id']}", headers=auth_headers(admin_token))
        assert resp.status_code == 400

    def test_user_cannot_deactivate(self, client, user_token, registered_admin):
        resp = client.delete(f"/users/{registered_admin['id']}", headers=auth_headers(user_token))
        assert resp.status_code == 403

    def test_deactivated_user_cannot_login(self, client, admin_token, registered_user, user_payload):
        client.delete(f"/users/{registered_user['id']}", headers=auth_headers(admin_token))
        resp = client.post("/auth/login", json={
            "email": user_payload["email"], "password": user_payload["password"]
        })
        assert resp.status_code == 401
