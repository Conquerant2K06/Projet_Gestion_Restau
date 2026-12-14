import hashlib
import random
from datetime import datetime, timedelta, date

from database import SessionLocal, engine, Base
import models

ADMIN_EMAIL = "admin@lacasebleue.ci"
ADMIN_PASSWORD = "Admin@2026!"

CATEGORIES = [
    "Entrées chaudes",
    "Entrées froides",
    "Fruits de mer",
    "Viandes",
    "Sauces africaines",
    "Pâtes",
    "Suppléments",
    "Desserts",
    "Boissons",
]

UNAVAILABLE = {"Salade de fruits"}  # pour démontrer l'état « Épuisé »

# (nom, catégorie, étiquette, prix FCFA, description, image)
DISHES = [
    # ---------- Entrées chaudes ----------
    ("Salade de chèvre chaud", "Entrées chaudes", "Entrée", 7000,
     "Salade tiède de chèvre frais, miel et noix sur lit de mesclun.",
     "https://images.unsplash.com/photo-1505253716362-afaea1d3d1af?auto=format&fit=crop&w=800&q=80"),
    ("Crevette sautée", "Entrées chaudes", "Populaire", 9000,
     "Crevettes sautées à l'ail, persil et beurre citronné.",
     "https://images.unsplash.com/photo-1625943553852-781c6dd46faa?auto=format&fit=crop&w=800&q=80"),
    ("Cuisse de grenouille", "Entrées chaudes", "Spécialité", 8000,
     "Cuisse de grenouille poêlée, beurre d'ail et persillade.",
     "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80"),
    ("Acra de morue", "Entrées chaudes", "Local", 5500,
     "Beignets de morue croustillants, sauce pimentée maison.",
     "https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?auto=format&fit=crop&w=800&q=80"),
    ("Œuf en cocotte", "Entrées chaudes", "Entrée", 5000,
     "Œuf cocotte crème, lardons fumés et herbes fraîches.",
     "https://images.unsplash.com/photo-1482049016688-2d3e1b311543?auto=format&fit=crop&w=800&q=80"),
    # ---------- Entrées froides ----------
    ("Carpaccio mixte", "Entrées froides", "Entrée", 9500,
     "Carpaccio de bœuf et de poisson, roquette, parmesan et huile d'olive.",
     "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80"),
    ("Carpaccio de bœuf", "Entrées froides", "Entrée", 8500,
     "Fines lamelles de bœuf, câpres, parmesan et citron.",
     "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80"),
    ("Carpaccio de poisson", "Entrées froides", "Entrée", 8000,
     "Poisson frais mariné au citron vert, avocat et coriandre.",
     "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=800&q=80"),
    ("Tartare d'avocat, crevettes et saumon", "Entrées froides", "Signature", 9500,
     "Avocat frais, crevettes roses et saumon, vinaigrette citronnée.",
     "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80"),
    # ---------- Fruits de mer ----------
    ("Brochette de fruits de mer", "Fruits de mer", "Populaire", 12000,
     "Brochette de crevettes, calamars et poisson grillés.",
     "https://images.unsplash.com/photo-1559737558-2f5a35f4523b?auto=format&fit=crop&w=800&q=80"),
    ("Gambas du chef", "Fruits de mer", "Signature", 16000,
     "Gambas flambées au pastis, riz parfumé et légumes croquants.",
     "https://images.unsplash.com/photo-1565680018434-b513d5e5fd47?auto=format&fit=crop&w=800&q=80"),
    ("Langouste", "Fruits de mer", "Premium", 25000,
     "Langouste grillée, beurre citronné et légumes de saison.",
     "https://images.unsplash.com/photo-1553247407-23251ce81f59?auto=format&fit=crop&w=800&q=80"),
    ("Chouchou de poisson", "Fruits de mer", "Local", 10000,
     "Poisson farci aux épices douces, sauce tomate et riz.",
     "https://images.unsplash.com/photo-1580476262798-bddd9f4b7369?auto=format&fit=crop&w=800&q=80"),
    ("Mi Case Bleue", "Fruits de mer", "Signature", 18000,
     "La spécialité de la maison : fruits de mer, sauce crémeuse et gratin.",
     "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=800&q=80"),
    # ---------- Viandes ----------
    ("Souris d'agneau", "Viandes", "Premium", 17000,
     "Souris d'agneau confite 7 heures, jus corsé et purée maison.",
     "https://images.unsplash.com/photo-1603360946369-dc9bb6258143?auto=format&fit=crop&w=800&q=80"),
    ("Magret de canard", "Viandes", "Signature", 16000,
     "Magret de canard rosé, sauce au poivre et pommes sarladaises.",
     "https://images.unsplash.com/photo-1432139555190-58524dae6a55?auto=format&fit=crop&w=800&q=80"),
    ("Carré d'agneau", "Viandes", "Premium", 18000,
     "Carré d'agneau grillé, herbes de Provence et gratin dauphinois.",
     "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80"),
    ("Échine de porc", "Viandes", "Populaire", 13000,
     "Échine de porc caramélisée, légumes rôtis et jus corsé.",
     "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80"),
    # ---------- Sauces africaines ----------
    ("Gnagnan de pistache", "Sauces africaines", "Local", 8000,
     "Sauce traditionnelle à la pistache, viande mijotée et riz parfumé.",
     "https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&w=800&q=80"),
    ("Kedjénou de pondeuses", "Sauces africaines", "Local", 9500,
     "Poulet fermier mijoté aux légumes, sauce kedjénou et attiéké.",
     "https://images.unsplash.com/photo-1598103442097-8b74394b95c6?auto=format&fit=crop&w=800&q=80"),
    ("Couscous de mouton", "Sauces africaines", "Populaire", 10000,
     "Couscous de mouton, légumes de saison et bouillon parfumé.",
     "https://images.unsplash.com/photo-1541518763669-27fef04b14ea?auto=format&fit=crop&w=800&q=80"),
    # ---------- Pâtes ----------
    ("Pâtes Djo de saumon", "Pâtes", "Signature", 11000,
     "Pâtes fraîches au saumon fumé, sauce crémeuse et herbes.",
     "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?auto=format&fit=crop&w=800&q=80"),
    ("Pâtes aux fruits de mer", "Pâtes", "Populaire", 12000,
     "Tagliatelles fraîches, crevettes, calamars et sauce safranée.",
     "https://images.unsplash.com/photo-1551183053-bf91a1d81141?auto=format&fit=crop&w=800&q=80"),
    ("Bolognaise", "Pâtes", "Classique", 9500,
     "Spaghetti, viande hachée, sauce tomate et parmesan.",
     "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?auto=format&fit=crop&w=800&q=80"),
    ("Carbonara", "Pâtes", "Classique", 10000,
     "Pâtes, lardons fumés, crème et parmesan.",
     "https://images.unsplash.com/photo-1612874742237-6526221588e3?auto=format&fit=crop&w=800&q=80"),
    # ---------- Suppléments ----------
    ("Tagliatelles", "Suppléments", "Supplément", 1500,
     "Supplément de tagliatelles fraîches.",
     "https://images.unsplash.com/photo-1551462147-ff29053bfc14?auto=format&fit=crop&w=800&q=80"),
    ("Spaghetti", "Suppléments", "Supplément", 1500,
     "Supplément de spaghetti.",
     "https://images.unsplash.com/photo-1551462147-ff29053bfc14?auto=format&fit=crop&w=800&q=80"),
    ("Linguine", "Suppléments", "Supplément", 1500,
     "Supplément de linguine.",
     "https://images.unsplash.com/photo-1551462147-ff29053bfc14?auto=format&fit=crop&w=800&q=80"),
    # ---------- Desserts ----------
    ("Bueno au chocolat", "Desserts", "Dessert", 5000,
     "Fondant au chocolat, cœur coulant et éclats de noisette.",
     "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=800&q=80"),
    ("Crème brûlée", "Desserts", "Classique", 4500,
     "Crème onctueuse à la vanille et caramel croquant.",
     "https://images.unsplash.com/photo-1470124182917-cc6e71b22ecc?auto=format&fit=crop&w=800&q=80"),
    ("Flan caramel", "Desserts", "Classique", 4500,
     "Flan maison au caramel et vanille bourbon.",
     "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=800&q=80"),
    ("Salade de fruits", "Desserts", "Frais", 4000,
     "Fruits frais de saison, sirop léger à la menthe.",
     "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?auto=format&fit=crop&w=800&q=80"),
    # ---------- Boissons ----------
    ("Jus naturel", "Boissons", "Frais", 2500,
     "Jus de fruits frais pressé à la commande (ananas, mangue, orange).",
     "https://images.unsplash.com/photo-1544145945-f90425340c7e?auto=format&fit=crop&w=800&q=80"),
    ("Bissap maison", "Boissons", "Local", 2000,
     "Infusion d'hibiscus glacée, menthe fraîche et note de gingembre.",
     "https://images.unsplash.com/photo-1546173159-315724a31696?auto=format&fit=crop&w=800&q=80"),
    ("Eau minérale", "Boissons", "Boisson", 1000,
     "Bouteille d'eau minérale 50 cl, plate ou pétillante.",
     "https://images.unsplash.com/photo-1560023907-5f339617ea30?auto=format&fit=crop&w=800&q=80"),
    ("Café gourmand", "Boissons", "Dessert", 3500,
     "Café expresso accompagné de trois mignardises maison.",
     "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=800&q=80"),
]

STOCK = [
    ("Tomates fraîches", 2.0, "kg", 5.0, "critique"),
    ("Huile de cuisson", 3.0, "L", 5.0, "bas"),
    ("Riz", 25.0, "kg", 10.0, "normal"),
    ("Poisson frais", 0.0, "kg", 8.0, "attente"),
    ("Crevettes", 6.0, "kg", 4.0, "normal"),
    ("Poulet fermier", 9.0, "kg", 6.0, "normal"),
    ("Filet de bœuf", 7.0, "kg", 5.0, "normal"),
    ("Bissap", 1.5, "kg", 3.0, "bas"),
]


def _hash_pw(pw: str) -> str:
    return hashlib.sha256(("lacasebleue$" + pw).encode()).hexdigest()


def _ensure_default_admin(db) -> bool:
    """Crée le compte admin par défaut s'il n'existe pas déjà. Retourne True s'il a été créé."""
    if db.query(models.User).filter(models.User.email == ADMIN_EMAIL).first():
        return False
    db.add(models.User(
        name="Administrateur",
        email=ADMIN_EMAIL,
        password_hash=_hash_pw(ADMIN_PASSWORD),
        role="admin",
    ))
    db.commit()
    return True


def seed(reset=False):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Le compte admin est créé à chaque démarrage s'il manque,
        # indépendamment de l'état des données de démonstration.
        admin_created = _ensure_default_admin(db)

        if db.query(models.Category).count() > 0 and not reset:
            return admin_created
        if reset:
            for mdl in (models.OrderItem, models.Order, models.Reservation, models.Dish,
                        models.Category, models.Table, models.StockItem, models.Client):
                db.query(mdl).delete()
            db.commit()

        # --- Catégories ---
        cats = {}
        for name in CATEGORIES:
            c = models.Category(name=name)
            db.add(c)
            db.flush()
            cats[name] = c

        # --- Plats ---
        dishes = {}
        for (name, cat, tag, price, desc, img) in DISHES:
            d = models.Dish(name=name, category_id=cats[cat].id, tag=tag, price=price,
                            description=desc, image_url=img,
                            available=(name not in UNAVAILABLE))
            db.add(d)
            db.flush()
            dishes[name] = d

        # --- Tables ---
        seats = [4, 2, 4, 6, 4, 2, 4, 6, 4, 2, 6, 4]
        for i in range(12):
            db.add(models.Table(number=f"{i + 1:02d}", seats=seats[i], status="free"))
        db.flush()
        for num, st in (("02", "busy"), ("03", "booked"), ("05", "busy"), ("07", "busy"), ("08", "busy")):
            t = db.query(models.Table).filter(models.Table.number == num).first()
            if t:
                t.status = st

        # --- Stocks ---
        for (ing, qty, unit, mn, st) in STOCK:
            db.add(models.StockItem(ingredient=ing, qty=qty, unit=unit, min_qty=mn, status=st))

        # --- Clients ---
        today_s = date.today().isoformat()
        two_days_ago = (date.today() - timedelta(days=2)).isoformat()
        for name, phone, cnt, pts, last in (
            ("Koné A.", "07 XX XX XX XX", 12, 240, today_s),
            ("Diallo M.", "05 XX XX XX XX", 8, 160, today_s),
            ("Marie K.", "01 XX XX XX XX", 5, 100, two_days_ago),
        ):
            db.add(models.Client(name=name, phone=phone, orders_count=cnt,
                                 points=pts, last_visit=last))

        # --- Commandes ---
        random.seed(20261214)
        methods = ["Espèces", "Wave", "Orange Money", "Carte"]
        modes = ["Sur place", "À emporter", "Livraison"]
        dish_list = list(dishes.values())
        seq = 1000

        def add_order(created, mode, table, customer, channel, items, status, method, paid, driver=None):
            nonlocal seq
            seq += 1
            subtotal = sum(d.price * q for d, q in items)
            fee = 1500 if mode == "Livraison" else 0
            o = models.Order(
                ref=f"#CB-{seq}", created_at=created, channel=channel, mode=mode,
                table_number=table, customer=customer, phone="", subtotal=subtotal,
                delivery_fee=fee, total=subtotal + fee, status=status,
                payment_method=method, paid=paid,
                invoice=f"FNE-2026-{seq}" if paid else None, driver=driver,
            )
            db.add(o)
            db.flush()
            for d, q in items:
                db.add(models.OrderItem(order_id=o.id, dish_id=d.id, name=d.name,
                                        price=d.price, qty=q))
            return o

        now = datetime.now()
        # 6 jours passés × 7 commandes
        for d in range(6, 0, -1):
            day = now - timedelta(days=d)
            for _ in range(7):
                created = day.replace(hour=12 + random.randrange(10),
                                      minute=random.randrange(60), second=0, microsecond=0)
                chosen = random.sample(dish_list, 1 + random.randrange(3))
                items = [(x, 1 + random.randrange(2)) for x in chosen]
                mode = random.choice(modes)
                add_order(created, mode,
                          f"{1 + random.randrange(12):02d}" if mode == "Sur place" else None,
                          "Client", "Serveur", items,
                          "livree" if mode == "Livraison" else "servie",
                          random.choice(methods), True,
                          "Yao K." if mode == "Livraison" else None)

        # Aujourd'hui (#CB-1043 → #CB-1048)
        D = lambda n: dishes[n]
        t0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
        at = lambda h, mn: t0.replace(hour=h, minute=mn)

        add_order(at(12, 45), "Sur place", "02", "Table 02", "Serveur",
                  [(D("Salade de chèvre chaud"), 1), (D("Chouchou de poisson"), 1), (D("Café gourmand"), 1)],
                  "servie", "Espèces", True)
        add_order(at(13, 10), "Sur place", "05", "Table 05", "Serveur",
                  [(D("Kedjénou de pondeuses"), 1), (D("Jus naturel"), 1)],
                  "servie", "Espèces", True)
        add_order(at(19, 41), "Livraison", None, "Diallo M.", "Téléphone",
                  [(D("Chouchou de poisson"), 1), (D("Bissap maison"), 1)],
                  "livree", "Wave", True, "Yao K.")
        add_order(at(19, 52), "Sur place", "03", "Table 03", "Panier",
                  [(D("Magret de canard"), 2), (D("Salade de chèvre chaud"), 1), (D("Crème brûlée"), 1)],
                  "servie", "Espèces", False)
        add_order(at(20, 8), "À emporter", None, "Koné A.", "Directe",
                  [(D("Jus naturel"), 2), (D("Bissap maison"), 2), (D("Salade de chèvre chaud"), 1), (D("Café gourmand"), 1)],
                  "prete", "Wave", True)
        add_order(at(20, 14), "Sur place", "08", "Table 08", "Serveur",
                  [(D("Chouchou de poisson"), 1), (D("Pâtes aux fruits de mer"), 1), (D("Jus naturel"), 2)],
                  "en_cuisine", "Espèces", False)

        # --- Réservations ---
        tomorrow_s = (date.today() + timedelta(days=1)).isoformat()
        db.add(models.Reservation(ref="CB-R101", date=today_s, time="20:30", people=2,
                                  service="diner", name="Awa T.", phone="07 XX XX XX XX",
                                  status="confirmee", deposit_amount=5000, deposit_method="Wave"))
        db.add(models.Reservation(ref="CB-R102", date=today_s, time="21:00", people=4,
                                  service="diner", name="Marie K.", phone="01 XX XX XX XX",
                                  status="confirmee", deposit_amount=10000, deposit_method="Wave"))
        db.add(models.Reservation(ref="CB-R103", date=tomorrow_s, time="19:30", people=2,
                                  service="diner", name="Jean B.", phone="05 XX XX XX XX",
                                  status="en_attente", deposit_amount=0, deposit_method=""))

        db.commit()
        return True
    finally:
        db.close()


def ensure_seeded():
    return seed(reset=False)


if __name__ == "__main__":
    import sys
    reset_flag = "--reset" in sys.argv
    created = seed(reset=reset_flag)
    print("Base initialisée / mise à jour avec les données de démonstration." if created
          else "Base déjà initialisée (utilisez --reset pour réinitialiser).")