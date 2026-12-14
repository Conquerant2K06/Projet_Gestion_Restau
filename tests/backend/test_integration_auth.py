"""Tests d'intégration — /api/auth/*."""
import pytest

pytestmark = pytest.mark.integration


class TestRegister:
    def test_register_ok(self, client):
        r = client.post("/api/auth/register", json={
            "name": "Jean Dupont",
            "email": "jean@example.com",
            "password": "Password123!",
        })
        assert r.status_code == 200
        b = r.json()
        assert b["email"] == "jean@example.com"
        assert b["name"] == "Jean Dupont"
        assert b["role"] == "user"           # jamais admin via inscription publique
        assert "password" not in b and "password_hash" not in b

    def test_register_duplicate(self, client):
        payload = {"name": "A", "email": "dup@example.com", "password": "Password123!"}
        client.post("/api/auth/register", json=payload)
        r = client.post("/api/auth/register", json=payload)
        assert r.status_code == 409

    def test_register_short_password(self, client):
        r = client.post("/api/auth/register", json={
            "name": "A", "email": "short@example.com", "password": "123",
        })
        assert r.status_code == 400

    def test_register_case_insensitive_email(self, client):
        r = client.post("/api/auth/register", json={
            "name": "A", "email": "CASE@Example.COM", "password": "Password123!",
        })
        assert r.status_code == 200
        assert r.json()["email"] == "case@example.com"


class TestLogin:
    def test_login_admin(self, client, admin_credentials):
        r = client.post("/api/auth/login", json=admin_credentials)
        assert r.status_code == 200
        assert r.json()["role"] == "admin"

    def test_login_wrong_password(self, client, admin_credentials):
        r = client.post("/api/auth/login", json={
            "email": admin_credentials["email"], "password": "wrong",
        })
        assert r.status_code == 401

    def test_login_unknown(self, client):
        r = client.post("/api/auth/login", json={
            "email": "unknown@example.com", "password": "Password123!",
        })
        assert r.status_code == 401

    def test_login_case_insensitive(self, client, admin_credentials):
        r = client.post("/api/auth/login", json={
            "email": admin_credentials["email"].upper(),
            "password": admin_credentials["password"],
        })
        assert r.status_code == 200

    def test_register_then_login(self, client):
        client.post("/api/auth/register", json={
            "name": "Marie", "email": "marie@example.com", "password": "Password123!",
        })
        r = client.post("/api/auth/login", json={
            "email": "marie@example.com", "password": "Password123!",
        })
        assert r.status_code == 200
        assert r.json()["name"] == "Marie" and r.json()["role"] == "user"