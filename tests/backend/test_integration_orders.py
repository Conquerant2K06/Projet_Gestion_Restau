"""Tests d'intégration — /api/orders.* et /api/kitchen."""
import pytest

pytestmark = pytest.mark.integration


class TestCreateOrder:
    def test_takeaway(self, client, sample_dish):
        r = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Koné A.", "phone": "0700000000",
            "payment_method": "Wave",
            "items": [{"dish_id": sample_dish["id"], "qty": 2}],
        })
        assert r.status_code == 200
        o = r.json()
        assert o["ref"].startswith("#CB-")
        assert o["subtotal"] == sample_dish["price"] * 2
        assert o["delivery_fee"] == 0
        assert o["paid"] is True
        assert o["invoice"].startswith("FNE-2026-")

    def test_delivery_adds_fee(self, client, sample_dish):
        o = client.post("/api/orders", json={
            "mode": "Livraison", "customer": "Diallo M.", "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        assert o["delivery_fee"] == 1500
        assert o["total"] == sample_dish["price"] + 1500
        assert o["paid"] is False and o["invoice"] is None

    def test_dine_in_marks_table_busy(self, client, sample_dish, sample_table):
        r = client.post("/api/orders", json={
            "mode": "Sur place", "table_number": sample_table["number"],
            "customer": "Table " + sample_table["number"], "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        })
        assert r.status_code == 200
        after = next(t for t in client.get("/api/tables").json()
                     if t["number"] == sample_table["number"])
        assert after["status"] == "busy"

    def test_empty_items_rejected(self, client):
        r = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "X", "items": [],
        })
        assert r.status_code == 400

    def test_client_auto_created(self, client, sample_dish):
        before = len(client.get("/api/clients").json())
        client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Nouveau Client",
            "phone": "0700000000", "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        })
        after = client.get("/api/clients").json()
        assert len(after) == before + 1
        c = next(x for x in after if x["name"] == "Nouveau Client")
        assert c["orders_count"] == 1 and c["points"] >= 10

    def test_same_client_increments(self, client, sample_dish):
        for _ in range(2):
            client.post("/api/orders", json={
                "mode": "À emporter", "customer": "Fidèle",
                "payment_method": "Espèces",
                "items": [{"dish_id": sample_dish["id"], "qty": 1}],
            })
        c = next(c for c in client.get("/api/clients").json() if c["name"] == "Fidèle")
        assert c["orders_count"] == 2


class TestListOrders:
    def test_filters(self, client, sample_dish):
        client.post("/api/orders", json={
            "mode": "À emporter", "channel": "Téléphone", "customer": "B",
            "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        })
        r = client.get("/api/orders?status=en_attente&channel=Téléphone")
        assert all(o["status"] == "en_attente" and o["channel"] == "Téléphone" for o in r.json())


class TestLifecycle:
    def test_full_dine_in(self, client, sample_dish):
        o = client.post("/api/orders", json={
            "mode": "Sur place", "table_number": "01",
            "customer": "Table 01", "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        oid = o["id"]
        assert client.patch(f"/api/orders/{oid}/status", json={"status": "en_cuisine"}).json()["status"] == "en_cuisine"
        assert client.patch(f"/api/orders/{oid}/status", json={"status": "prete"}).json()["status"] == "prete"
        r = client.post(f"/api/orders/{oid}/pay").json()
        assert r["paid"] is True and r["status"] == "servie" and r["invoice"]

    def test_delivery_flow(self, client, sample_dish):
        o = client.post("/api/orders", json={
            "mode": "Livraison", "customer": "Paul N.", "payment_method": "Wave",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        assert client.patch(f"/api/orders/{o['id']}/driver", json={"driver": "Yao K."}).json()["driver"] == "Yao K."
        assert client.post(f"/api/orders/{o['id']}/pay").json()["status"] == "livree"

    def test_unknown_order(self, client):
        assert client.patch("/api/orders/999999/status", json={"status": "prete"}).status_code == 404
        assert client.post("/api/orders/999999/pay").status_code == 404


class TestKitchen:
    def test_only_active_orders(self, client, sample_dish):
        o1 = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "A", "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        o2 = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "B", "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        client.post(f"/api/orders/{o2['id']}/pay")
        refs = [o["ref"] for o in client.get("/api/kitchen").json()]
        assert o1["ref"] in refs and o2["ref"] not in refs