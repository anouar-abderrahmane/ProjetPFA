"""Tests des routes admin : dashboard, journal d'audit."""
import pytest
from backend.tests.conftest import auth_headers


class TestDashboard:
    def test_admin_gets_dashboard(self, client, admin_token):
        resp = client.get("/admin/dashboard", headers=auth_headers(admin_token))
        assert resp.status_code == 200
        data = resp.json()
        assert "tickets" in data
        assert "users" in data
        assert "recent_activity" in data
        assert "total" in data["tickets"]
        assert "open" in data["tickets"]

    def test_user_cannot_access_dashboard(self, client, user_token):
        resp = client.get("/admin/dashboard", headers=auth_headers(user_token))
        assert resp.status_code == 403

    def test_no_auth_cannot_access_dashboard(self, client):
        resp = client.get("/admin/dashboard")
        assert resp.status_code == 401

    def test_dashboard_counts_tickets(self, client, admin_token, user_token):
        # Crée 2 tickets en tant qu'user
        for i in range(2):
            client.post("/tickets/", json={
                "title": f"Ticket {i}", "description": "desc", "priority": "medium"
            }, headers=auth_headers(user_token))

        resp = client.get("/admin/dashboard", headers=auth_headers(admin_token))
        assert resp.json()["tickets"]["total"] >= 2
        assert resp.json()["tickets"]["open"] >= 2

    def test_dashboard_counts_users(self, client, admin_token, registered_user):
        resp = client.get("/admin/dashboard", headers=auth_headers(admin_token))
        assert resp.json()["users"]["total"] >= 2  # user + admin


class TestAuditLogs:
    def test_admin_gets_audit_logs(self, client, admin_token, registered_user):
        resp = client.get("/admin/audit-logs", headers=auth_headers(admin_token))
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_audit_logs_contain_register_action(self, client, admin_token, registered_user):
        resp = client.get("/admin/audit-logs", headers=auth_headers(admin_token))
        actions = [log["action"] for log in resp.json()]
        assert "user_registered" in actions

    def test_audit_logs_contain_login_action(self, client, admin_token, user_token):
        resp = client.get("/admin/audit-logs", headers=auth_headers(admin_token))
        actions = [log["action"] for log in resp.json()]
        assert "user_login" in actions

    def test_user_cannot_access_audit_logs(self, client, user_token):
        resp = client.get("/admin/audit-logs", headers=auth_headers(user_token))
        assert resp.status_code == 403

    def test_no_auth_cannot_access_audit_logs(self, client):
        resp = client.get("/admin/audit-logs")
        assert resp.status_code == 401

    def test_audit_log_created_on_ticket_create(self, client, admin_token, user_token):
        client.post("/tickets/", json={
            "title": "Audit test", "description": "desc", "priority": "low"
        }, headers=auth_headers(user_token))
        resp = client.get("/admin/audit-logs", headers=auth_headers(admin_token))
        actions = [log["action"] for log in resp.json()]
        assert "ticket_created" in actions
