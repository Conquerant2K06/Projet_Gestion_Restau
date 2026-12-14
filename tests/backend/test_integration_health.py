"""Tests d'intégration — santé de l'API et fichiers statiques."""
import pytest

pytestmark = pytest.mark.integration


class TestHealth:
    def test_health_ok(self, client):
        r = client.get("/api/health")
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "ok" and body["app"] == "LA CASE BLEUE"


class TestStaticFiles:
    def test_index_served(self, client):
        r = client.get("/")
        assert r.status_code == 200 and "LA CASE BLEUE" in r.text

    def test_admin_served(self, client):
        r = client.get("/admin.html")
        assert r.status_code == 200

    def test_public_css(self, client):
        r = client.get("/css/public.css")
        assert r.status_code == 200 and "[hidden]" in r.text

    def test_public_js(self, client):
        r = client.get("/js/public.js")
        assert r.status_code == 200

    def test_unknown_returns_404(self, client):
        r = client.get("/this-does-not-exist")
        assert r.status_code == 404