"""Tests d'intégration — stock, dashboard, caisse, livraisons, clients, rapports."""
import pytest

pytestmark = pytest.mark.integration


class TestStock:
    def test_list(self, client):
        items = client.get("/api/stock").json()
        assert len(items) == 8
        assert any(i["ingredient"] == "Tomates fraîches" for i in items)

    def test_entry_increases_and_normalises(self, client):
        tom = next(i for i in client.get("/api/stock").json()
                   if i["ingredient"] == "Tomates fraîches")
        assert tom["status"] == "critique"
        r = client.post(f"/api/stock/{tom['id']}/entry", json={"qty": 10})
        assert r.status_code == 200
        assert r.json()["qty"] == tom["qty"] + 10
        assert r.json()["status"] == "normal"

    def test_entry_unknown(self, client):
        assert client.post("/api/stock/999999/entry", json={"qty": 5}).status_code == 404


class TestDashboard:
    def test_structure(self, client):
        body = client.get("/api/dashboard").json()
        for k in ("date", "ca_today", "ca_delta_pct", "orders_today",
                  "orders_delta", "tables_occupied", "tables_total",
                  "alerts_count", "alerts", "recent_orders",
                  "categories", "activity"):
            assert k in body, f"Clé manquante : {k}"
        assert body["tables_total"] == 12

    def test_reflects_new_order(self, client, sample_dish):
        before = client.get("/api/dashboard").json()
        client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Dash Test",
            "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        })
        after = client.get("/api/dashboard").json()
        assert after["orders_today"] == before["orders_today"] + 1
        assert after["ca_today"] == before["ca_today"] + sample_dish["price"]


class TestCash:
    def test_structure(self, client):
        body = client.get("/api/cash").json()
        for k in ("total", "especes", "mobile", "carte",
                  "especes_pct", "mobile_pct", "carte_pct", "recent"):
            assert k in body

    def test_wave_order_counted_immediately(self, client, sample_dish):
        before = client.get("/api/cash").json()["total"]
        o = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Cash Wave",
            "payment_method": "Wave",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        assert client.get("/api/cash").json()["total"] == before + o["total"]

    def test_especes_counted_after_payment(self, client, sample_dish):
        before = client.get("/api/cash").json()["total"]
        o = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Cash Espèces",
            "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        assert client.get("/api/cash").json()["total"] == before
        client.post(f"/api/orders/{o['id']}/pay")
        assert client.get("/api/cash").json()["total"] == before + o["total"]


class TestDeliveries:
    def test_delivery_only(self, client, sample_dish):
        client.post("/api/orders", json={
            "mode": "Livraison", "customer": "Deliv Test",
            "payment_method": "Wave",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        })
        deliveries = client.get("/api/deliveries").json()
        assert all(o["mode"] == "Livraison" for o in deliveries)
        assert any(o["customer"] == "Deliv Test" for o in deliveries)


class TestClients:
    def test_sorted_by_points_desc(self, client):
        points = [c["points"] for c in client.get("/api/clients").json()]
        assert points == sorted(points, reverse=True)


class TestReports:
    def test_weekly(self, client):
        body = client.get("/api/reports/weekly").json()
        assert len(body["days"]) == 7
        assert all("label" in d and "ca" in d and "count" in d for d in body["days"])
        assert "panier_moyen" in body and "total_orders" in body