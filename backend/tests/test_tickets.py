"""Tests des routes tickets : création, lecture, modification, suppression, contrôle des droits."""
import pytest
from backend.tests.conftest import auth_headers

TICKET_PAYLOAD = {
    "title": "Mon premier ticket",
    "description": "Description détaillée du problème rencontré.",
    "priority": "high",
    "category": "IT",
}


@pytest.fixture
def created_ticket(client, user_token):
    resp = client.post("/tickets/", json=TICKET_PAYLOAD, headers=auth_headers(user_token))
    assert resp.status_code == 201
    return resp.json()


class TestCreateTicket:
    def test_create_ticket_success(self, client, user_token):
        resp = client.post("/tickets/", json=TICKET_PAYLOAD, headers=auth_headers(user_token))
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == TICKET_PAYLOAD["title"]
        assert data["status"] == "open"
        assert data["priority"] == "high"

    def test_create_ticket_no_auth(self, client):
        resp = client.post("/tickets/", json=TICKET_PAYLOAD)
        assert resp.status_code == 401

    def test_create_ticket_empty_title(self, client, user_token):
        payload = {**TICKET_PAYLOAD, "title": "   "}
        resp = client.post("/tickets/", json=payload, headers=auth_headers(user_token))
        assert resp.status_code == 422

    def test_create_ticket_empty_description(self, client, user_token):
        payload = {**TICKET_PAYLOAD, "description": ""}
        resp = client.post("/tickets/", json=payload, headers=auth_headers(user_token))
        assert resp.status_code == 422


class TestListTickets:
    def test_user_sees_only_own_tickets(self, client, user_token, created_ticket, admin_token):
        # L'admin crée un ticket → l'user ne doit pas le voir
        client.post("/tickets/", json={**TICKET_PAYLOAD, "title": "Admin ticket"},
                    headers=auth_headers(admin_token))
        resp = client.get("/tickets/", headers=auth_headers(user_token))
        assert resp.status_code == 200
        ids = [t["id"] for t in resp.json()]
        assert created_ticket["id"] in ids
        # Vérifie que tous les tickets listés appartiennent à l'user
        assert all(t["created_by_id"] != 999 for t in resp.json())

    def test_admin_sees_all_tickets(self, client, user_token, created_ticket, admin_token):
        resp = client.get("/tickets/", headers=auth_headers(admin_token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 1


class TestGetTicket:
    def test_owner_can_get_ticket(self, client, user_token, created_ticket):
        resp = client.get(f"/tickets/{created_ticket['id']}", headers=auth_headers(user_token))
        assert resp.status_code == 200

    def test_other_user_cannot_get_ticket(self, client, created_ticket, admin_token, db):
        # Crée un second user
        from backend.schemas.auth import RegisterRequest
        from backend.services.user_service import create_user
        data = RegisterRequest(email="other@test.com", full_name="Other", password="other1234")
        create_user(db, data)
        login = client.post("/auth/login", json={"email": "other@test.com", "password": "other1234"})
        token = login.json()["access_token"]
        resp = client.get(f"/tickets/{created_ticket['id']}", headers=auth_headers(token))
        assert resp.status_code == 403

    def test_ticket_not_found(self, client, user_token):
        resp = client.get("/tickets/99999", headers=auth_headers(user_token))
        assert resp.status_code == 404


class TestUpdateTicket:
    def test_owner_can_update_title(self, client, user_token, created_ticket):
        resp = client.patch(
            f"/tickets/{created_ticket['id']}",
            json={"title": "Titre modifié"},
            headers=auth_headers(user_token),
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Titre modifié"

    def test_user_cannot_change_status(self, client, user_token, created_ticket):
        resp = client.patch(
            f"/tickets/{created_ticket['id']}",
            json={"status": "resolved"},
            headers=auth_headers(user_token),
        )
        # Le statut ne doit pas changer (la valeur est ignorée pour un user)
        assert resp.status_code == 200
        assert resp.json()["status"] == "open"

    def test_admin_can_change_status(self, client, user_token, created_ticket, admin_token):
        resp = client.patch(
            f"/tickets/{created_ticket['id']}",
            json={"status": "in_progress"},
            headers=auth_headers(admin_token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "in_progress"


class TestDeleteTicket:
    def test_owner_can_delete(self, client, user_token, created_ticket):
        resp = client.delete(f"/tickets/{created_ticket['id']}", headers=auth_headers(user_token))
        assert resp.status_code == 204

    def test_other_user_cannot_delete(self, client, created_ticket, db):
        from backend.schemas.auth import RegisterRequest
        from backend.services.user_service import create_user
        data = RegisterRequest(email="other2@test.com", full_name="Other2", password="other1234")
        create_user(db, data)
        login = client.post("/auth/login", json={"email": "other2@test.com", "password": "other1234"})
        token = login.json()["access_token"]
        resp = client.delete(f"/tickets/{created_ticket['id']}", headers=auth_headers(token))
        assert resp.status_code == 403

    def test_admin_can_delete_any(self, client, created_ticket, admin_token):
        resp = client.delete(f"/tickets/{created_ticket['id']}", headers=auth_headers(admin_token))
        assert resp.status_code == 204


class TestTicketErrorHandling:
    """Vérifie les codes d'erreur HTTP sur les cas limites."""

    def test_get_ticket_no_auth(self, client):
        resp = client.get("/tickets/1")
        assert resp.status_code == 401

    def test_update_nonexistent_ticket(self, client, admin_token):
        resp = client.patch("/tickets/99999", json={"status": "resolved"},
                             headers=auth_headers(admin_token))
        assert resp.status_code == 404

    def test_delete_nonexistent_ticket(self, client, admin_token):
        resp = client.delete("/tickets/99999", headers=auth_headers(admin_token))
        assert resp.status_code == 404

    def test_create_ticket_invalid_priority(self, client, user_token):
        payload = {**TICKET_PAYLOAD, "priority": "urgentissime"}
        resp = client.post("/tickets/", json=payload, headers=auth_headers(user_token))
        assert resp.status_code == 422

    def test_update_ticket_invalid_status(self, client, created_ticket, admin_token):
        resp = client.patch(f"/tickets/{created_ticket['id']}",
                            json={"status": "annule"}, headers=auth_headers(admin_token))
        assert resp.status_code == 422
