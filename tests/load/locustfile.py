"""
Tests de charge — LA CASE BLEUE
Lancement :
    locust -f tests/load/locustfile.py --host=http://127.0.0.1:8000

Répartition des utilisateurs virtuels :
    - 70 % BrowserUser      : consulte la carte et passe commande
    - 20 % ReservationUser  : réserve une table
    - 10 % AdminUser        : surveille dashboard, cuisine, caisse

Ramp-up suggéré (dans l'interface web Locust) :
    Smoke  : 10 utilisateurs, 1 u/s, 2 min
    Normal : 50 utilisateurs, 5 u/s, 5 min
    Stress : 200 utilisateurs, 10 u/s, 10 min
"""
import random
from locust import HttpUser, task, between, tag


class BrowserUser(HttpUser):
    """Client qui consulte la carte et passe commande."""
    weight = 7
    wait_time = between(1, 3)

    def on_start(self):
        r = self.client.get("/api/dishes?available=true")
        self.dishes = r.json() if r.status_code == 200 else []
        self.cats = [c["name"] for c in self.client.get("/api/categories").json()]

    @task(5)
    @tag("browse")
    def browse_menu(self):
        self.client.get("/api/dishes")

    @task(3)
    @tag("browse")
    def filter_category(self):
        if self.cats:
            cat = random.choice(self.cats)
            self.client.get(f"/api/dishes?category={cat}",
                            name="/api/dishes?category=[cat]")

    @task(2)
    @tag("browse")
    def search(self):
        q = random.choice(["carbonara", "gambas", "agneau", "chocolat"])
        self.client.get(f"/api/dishes?q={q}", name="/api/dishes?q=[q]")

    @task(3)
    @tag("order")
    def order_takeaway(self):
        if not self.dishes:
            return
        d = random.choice(self.dishes)
        self.client.post("/api/orders", json={
            "mode": "À emporter", "customer": f"LT{random.randint(1, 99999)}",
            "phone": "0700000000", "payment_method": "Wave",
            "channel": "En ligne",
            "items": [{"dish_id": d["id"], "qty": random.randint(1, 2)}],
        }, name="/api/orders [à emporter]")

    @task(2)
    @tag("order")
    def order_delivery(self):
        if not self.dishes:
            return
        d = random.choice(self.dishes)
        self.client.post("/api/orders", json={
            "mode": "Livraison", "customer": f"LD{random.randint(1, 99999)}",
            "phone": "0700000000", "payment_method": "Orange Money",
            "channel": "En ligne",
            "items": [{"dish_id": d["id"], "qty": 1}],
        }, name="/api/orders [livraison]")

    @task(1)
    @tag("order")
    def order_dine_in(self):
        if not self.dishes:
            return
        tables = self.client.get("/api/tables").json()
        free = [t for t in tables if t["status"] == "free"]
        if not free:
            return
        t = random.choice(free)
        d = random.choice(self.dishes)
        self.client.post("/api/orders", json={
            "mode": "Sur place", "table_number": t["number"],
            "customer": f"Table {t['number']}", "payment_method": "Espèces",
            "channel": "Serveur",
            "items": [{"dish_id": d["id"], "qty": 1}],
        }, name="/api/orders [sur place]")


class ReservationUser(HttpUser):
    weight = 2
    wait_time = between(2, 5)

    @task
    @tag("reservation")
    def book(self):
        self.client.post("/api/reservations", json={
            "date": "2026-12-25",
            "time": random.choice(["12:00", "13:00", "19:30", "20:00", "21:00"]),
            "people": random.randint(2, 6),
            "service": random.choice(["dejeuner", "diner"]),
            "name": f"LR{random.randint(1, 99999)}",
            "phone": "0700000000", "email": "load@example.com", "notes": "",
        })

    @task(1)
    @tag("health")
    def health(self):
        self.client.get("/api/health")


class AdminUser(HttpUser):
    weight = 1
    wait_time = between(2, 6)

    @task(4)
    @tag("admin")
    def dashboard(self):
        self.client.get("/api/dashboard")

    @task(3)
    @tag("admin")
    def kitchen(self):
        self.client.get("/api/kitchen")

    @task(2)
    @tag("admin")
    def cash(self):
        self.client.get("/api/cash")

    @task(2)
    @tag("admin")
    def orders(self):
        self.client.get("/api/orders")

    @task(1)
    @tag("admin")
    def reports(self):
        self.client.get("/api/reports/weekly")

    @task(1)
    @tag("admin")
    def stock(self):
        self.client.get("/api/stock")

    @task(1)
    @tag("admin")
    def clients(self):
        self.client.get("/api/clients")

    @task(1)
    @tag("admin")
    def advance_status(self):
        kitchen = self.client.get("/api/kitchen").json()
        if not kitchen:
            return
        o = random.choice(kitchen)
        nxt = {
            "en_attente": "en_cuisine",
            "en_cuisine": "prete",
            "prete": "servie" if o["mode"] != "Livraison" else "livree",
        }.get(o["status"])
        if nxt:
            self.client.patch(f"/api/orders/{o['id']}/status",
                              json={"status": nxt},
                              name="/api/orders/{id}/status [advance]")