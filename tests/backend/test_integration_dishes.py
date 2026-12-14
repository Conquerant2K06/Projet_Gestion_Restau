"""Tests d'intégration — /api/categories et /api/dishes."""
import pytest

pytestmark = pytest.mark.integration


class TestCategories:
    def test_list(self, client):
        r = client.get("/api/categories")
        assert r.status_code == 200
        cats = r.json()
        assert len(cats) == 9
        names = [c["name"] for c in cats]
        for expected in ("Entrées chaudes", "Fruits de mer", "Desserts"):
            assert expected in names


class TestDishes:
    def test_list_all(self, client):
        r = client.get("/api/dishes")
        assert r.status_code == 200 and len(r.json()) >= 30

    def test_filter_available(self, client):
        names = [d["name"] for d in client.get("/api/dishes?available=true").json()]
        assert "Salade de fruits" not in names

    def test_filter_unavailable(self, client):
        names = [d["name"] for d in client.get("/api/dishes?available=false").json()]
        assert "Salade de fruits" in names

    def test_filter_by_category(self, client):
        dishes = client.get("/api/dishes?category=Viandes").json()
        assert dishes and all(d["category"]["name"] == "Viandes" for d in dishes)

    def test_search(self, client):
        dishes = client.get("/api/dishes?q=carbonara").json()
        assert any("arbonara" in d["name"] for d in dishes)

    def test_create(self, client):
        cats = client.get("/api/categories").json()
        cat_id = next(c["id"] for c in cats if c["name"] == "Desserts")
        r = client.post("/api/dishes", json={
            "name": "Tiramisu maison", "description": "Café et mascarpone.",
            "price": 4500, "tag": "Dessert",
            "image_url": "https://example.com/t.jpg", "available": True,
            "category_id": cat_id,
        })
        assert r.status_code == 200
        b = r.json()
        assert b["name"] == "Tiramisu maison" and b["category"]["name"] == "Desserts"

    def test_update(self, client):
        d = client.get("/api/dishes").json()[0]
        r = client.put(f"/api/dishes/{d['id']}", json={
            "name": d["name"] + " (modifié)", "description": d["description"],
            "price": d["price"] + 500, "tag": d["tag"],
            "image_url": d["image_url"], "available": d["available"],
            "category_id": d["category"]["id"],
        })
        assert r.status_code == 200 and r.json()["price"] == d["price"] + 500

    def test_update_unknown(self, client):
        r = client.put("/api/dishes/999999", json={
            "name": "X", "price": 1000, "category_id": 1,
        })
        assert r.status_code == 404

    def test_toggle_availability(self, client):
        d = client.get("/api/dishes?available=true").json()[0]
        r = client.patch(f"/api/dishes/{d['id']}/availability")
        assert r.status_code == 200 and r.json()["available"] is False
        client.patch(f"/api/dishes/{d['id']}/availability")  # remettre

    def test_delete(self, client):
        cat_id = client.get("/api/categories").json()[0]["id"]
        created = client.post("/api/dishes", json={
            "name": "À supprimer", "price": 1000, "category_id": cat_id,
        }).json()
        assert client.delete(f"/api/dishes/{created['id']}").status_code == 200
        assert client.delete(f"/api/dishes/{created['id']}").status_code == 404