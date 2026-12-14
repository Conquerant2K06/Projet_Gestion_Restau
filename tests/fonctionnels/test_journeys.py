"""Tests fonctionnels — scénarios utilisateur complets."""
import pytest

pytestmark = pytest.mark.functional


class TestClientJourney:
    def test_browse_order_reserve(self, client):
        # 1. Consulter la carte
        dishes = client.get("/api/dishes?available=true").json()
        assert len(dishes) >= 30

        # 2. Commander 2 plats à emporter
        d1, d2 = dishes[0], dishes[1]
        order = client.post("/api/orders", json={
            "mode": "À emporter", "customer": "Koné A.",
            "phone": "0700000000", "payment_method": "Wave",
            "items": [{"dish_id": d1["id"], "qty": 2},
                      {"dish_id": d2["id"], "qty": 1}],
        }).json()
        assert order["total"] == d1["price"] * 2 + d2["price"]
        assert order["paid"] is True

        # 3. Réserver une table pour 4
        res = client.post("/api/reservations", json={
            "date": "2026-12-20", "time": "20:00", "people": 4,
            "service": "diner", "name": "Koné A.", "phone": "0700000000",
            "notes": "Terrasse si possible",
        }).json()
        assert res["status"] == "confirmee"


class TestAdminJourney:
    def test_order_processed_and_paid(self, client, sample_dish, sample_table):
        order = client.post("/api/orders", json={
            "mode": "Sur place", "table_number": sample_table["number"],
            "customer": "Table " + sample_table["number"], "payment_method": "Espèces",
            "items": [{"dish_id": sample_dish["id"], "qty": 1}],
        }).json()
        assert order["status"] == "en_attente" and order["paid"] is False

        # Apparaît dans /api/kitchen
        assert any(o["ref"] == order["ref"] for o in client.get("/api/kitchen").json())

        # Progression
        client.patch(f"/api/orders/{order['id']}/status", json={"status": "en_cuisine"})
        client.patch(f"/api/orders/{order['id']}/status", json={"status": "prete"})
        r = client.post(f"/api/orders/{order['id']}/pay").json()
        assert r["paid"] and r["status"] == "servie" and r["invoice"]

        # CA mis à jour
        assert client.get("/api/dashboard").json()["ca_today"] >= order["total"]


class TestDeliveryJourney:
    def test_full_delivery(self, client, sample_dish):
        order = client.post("/api/orders", json={
            "mode": "Livraison", "customer": "Awa T.",
            "phone": "0100000000", "payment_method": "Orange Money",
            "items": [{"dish_id": sample_dish["id"], "qty": 2}],
        }).json()
        assert order["delivery_fee"] == 1500 and order["paid"] is True

        assert any(o["ref"] == order["ref"] for o in client.get("/api/deliveries").json())

        client.patch(f"/api/orders/{order['id']}/driver", json={"driver": "Koné S."})
        client.patch(f"/api/orders/{order['id']}/status", json={"status": "livree"})
        # Livrée → plus dans /api/kitchen
        refs = [o["ref"] for o in client.get("/api/kitchen").json()]
        assert order["ref"] not in refs


class TestStockJourney:
    def test_replenish_clears_alert(self, client):
        critiques = [i for i in client.get("/api/stock").json() if i["status"] == "critique"]
        assert critiques, "Le seed doit avoir au moins un ingrédient critique"
        target = critiques[0]

        r = client.post(f"/api/stock/{target['id']}/entry", json={"qty": 20}).json()
        assert r["status"] == "normal"

        alerts = [a["ingredient"] for a in client.get("/api/dashboard").json()["alerts"]]
        assert target["ingredient"] not in alerts


class TestAuthJourney:
    def test_register_never_admin(self, client):
        r = client.post("/api/auth/register", json={
            "name": "Test", "email": "j@example.com", "password": "Password123!",
        })
        assert r.status_code == 200 and r.json()["role"] == "user"

    def test_admin_can_login(self, client, admin_credentials):
        r = client.post("/api/auth/login", json=admin_credentials)
        assert r.status_code == 200 and r.json()["role"] == "admin"