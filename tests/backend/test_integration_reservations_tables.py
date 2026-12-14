"""Tests d'intégration — /api/reservations et /api/tables."""
import pytest

pytestmark = pytest.mark.integration


class TestReservations:
    def test_create(self, client):
        r = client.post("/api/reservations", json={
            "date": "2026-12-25", "time": "20:00", "people": 4,
            "service": "diner", "name": "Marie K.", "phone": "0700000000",
            "email": "marie@example.com", "notes": "Anniversaire",
        })
        assert r.status_code == 200
        res = r.json()
        assert res["ref"].startswith("CB-R")
        assert res["status"] == "confirmee" and res["people"] == 4

    def test_refs_are_unique(self, client):
        refs = set()
        for i in range(5):
            r = client.post("/api/reservations", json={
                "date": "2026-12-25", "time": "20:00",
                "name": f"C{i}", "phone": "0700000000",
            })
            refs.add(r.json()["ref"])
        assert len(refs) == 5

    def test_update_status(self, client):
        r = client.post("/api/reservations", json={
            "date": "2026-12-25", "time": "20:00",
            "name": "Test", "phone": "0700000000",
        })
        rid = r.json()["id"]
        r = client.patch(f"/api/reservations/{rid}", json={"status": "annulee"})
        assert r.json()["status"] == "annulee"

    def test_update_unknown(self, client):
        assert client.patch("/api/reservations/999999", json={"status": "annulee"}).status_code == 404


class TestTables:
    def test_list(self, client):
        tables = client.get("/api/tables").json()
        assert len(tables) == 12
        assert all("number" in t and "seats" in t and "status" in t for t in tables)

    def test_initial_state(self, client):
        by_num = {t["number"]: t["status"] for t in client.get("/api/tables").json()}
        assert by_num["01"] == "free"
        assert by_num["02"] == "busy"
        assert by_num["03"] == "booked"

    def test_toggle(self, client):
        free = next(t for t in client.get("/api/tables").json() if t["status"] == "free")
        r = client.patch(f"/api/tables/{free['id']}", json={"status": "busy"})
        assert r.status_code == 200 and r.json()["status"] == "busy"
        client.patch(f"/api/tables/{free['id']}", json={"status": "free"})

    def test_unknown(self, client):
        assert client.patch("/api/tables/999999", json={"status": "busy"}).status_code == 404