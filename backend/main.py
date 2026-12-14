import os
from datetime import datetime, date, timedelta
from typing import List, Optional
import hashlib
import json as _json
import asyncio as _asyncio
import sys as _sys
from fastapi.responses import HTMLResponse
from dashboard_html import DASHBOARD_HTML
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import engine, SessionLocal, Base
import models
import schemas
from seed import ensure_seeded

Base.metadata.create_all(bind=engine)


def _ensure_user_role_column():
    """Migration à chaud : ajoute la colonne `role` si la table users existe sans elle."""
    with engine.connect() as conn:
        cols = [row[1] for row in conn.exec_driver_sql("PRAGMA table_info(users)").fetchall()]
        if cols and "role" not in cols:
            conn.exec_driver_sql(
                "ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'"
            )
            conn.commit()


_ensure_user_role_column()
ensure_seeded()

app = FastAPI(title="LA CASE BLEUE — API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FR_DAYS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
FR_DAYS_SHORT = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
FR_MONTHS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
             "août", "septembre", "octobre", "novembre", "décembre"]

ORDER_LABELS = {
    "en_attente": "En attente", "en_cuisine": "En cuisine", "prete": "Prête",
    "servie": "Servie", "livree": "Livrée", "annulee": "Annulée",
}


def fr_date(d: date) -> str:
    return f"{FR_DAYS[d.weekday()]} {d.day} {FR_MONTHS[d.month - 1]} {d.year}"


def ago(ts: datetime) -> str:
    if ts is None:
        return ""
    mins = int((datetime.now() - ts).total_seconds() // 60)
    if mins < 1:
        return "À l'instant"
    if mins < 60:
        return f"Il y a {mins} minutes"
    h = mins // 60
    if h < 24:
        return f"Il y a {h} heure{'s' if h > 1 else ''}"
    j = h // 24
    return f"Il y a {j} jour{'s' if j > 1 else ''}"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------------ CATEGORIES
@app.get("/api/categories", response_model=List[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).order_by(models.Category.id).all()


# ------------------------------------------------------------------ DISHES
@app.get("/api/dishes", response_model=List[schemas.DishOut])
def list_dishes(category: Optional[str] = None, available: Optional[bool] = None,
                q: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Dish)
    if category and category != "Tous":
        query = query.join(models.Category).filter(models.Category.name == category)
    if available is not None:
        query = query.filter(models.Dish.available == available)
    if q:
        query = query.filter(models.Dish.name.ilike(f"%{q}%"))
    return query.order_by(models.Dish.id).all()


@app.post("/api/dishes", response_model=schemas.DishOut)
def create_dish(payload: schemas.DishIn, db: Session = Depends(get_db)):
    dish = models.Dish(**payload.model_dump())
    db.add(dish)
    db.commit()
    db.refresh(dish)
    return dish


@app.put("/api/dishes/{dish_id}", response_model=schemas.DishOut)
def update_dish(dish_id: int, payload: schemas.DishIn, db: Session = Depends(get_db)):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(404, "Plat introuvable")
    for k, v in payload.model_dump().items():
        setattr(dish, k, v)
    db.commit()
    db.refresh(dish)
    return dish


@app.patch("/api/dishes/{dish_id}/availability")
def toggle_availability(dish_id: int, db: Session = Depends(get_db)):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(404, "Plat introuvable")
    dish.available = not dish.available
    db.commit()
    return {"id": dish.id, "available": dish.available}


@app.delete("/api/dishes/{dish_id}")
def delete_dish(dish_id: int, db: Session = Depends(get_db)):
    dish = db.query(models.Dish).filter(models.Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(404, "Plat introuvable")
    db.delete(dish)
    db.commit()
    return {"ok": True}


# ------------------------------------------------------------------ TABLES
@app.get("/api/tables", response_model=List[schemas.TableOut])
def list_tables(db: Session = Depends(get_db)):
    return db.query(models.Table).order_by(models.Table.number).all()


@app.patch("/api/tables/{table_id}", response_model=schemas.TableOut)
def update_table(table_id: int, payload: schemas.TableStatusIn, db: Session = Depends(get_db)):
    t = db.query(models.Table).filter(models.Table.id == table_id).first()
    if not t:
        raise HTTPException(404, "Table introuvable")
    t.status = payload.status
    db.commit()
    db.refresh(t)
    return t


# ------------------------------------------------------------------ RESERVATIONS
@app.get("/api/reservations", response_model=List[schemas.ReservationOut])
def list_reservations(db: Session = Depends(get_db)):
    return db.query(models.Reservation).order_by(models.Reservation.id.desc()).all()


@app.post("/api/reservations", response_model=schemas.ReservationOut)
def create_reservation(payload: schemas.ReservationIn, db: Session = Depends(get_db)):
    count = db.query(models.Reservation).count()
    ref = f"CB-R{100 + count + 1}"
    r = models.Reservation(ref=ref, **payload.model_dump(), status="confirmee")
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


@app.patch("/api/reservations/{res_id}", response_model=schemas.ReservationOut)
def update_reservation(res_id: int, payload: schemas.ReservationStatusIn, db: Session = Depends(get_db)):
    r = db.query(models.Reservation).filter(models.Reservation.id == res_id).first()
    if not r:
        raise HTTPException(404, "Réservation introuvable")
    r.status = payload.status
    db.commit()
    db.refresh(r)
    return r


# ------------------------------------------------------------------ ORDERS
@app.get("/api/orders", response_model=List[schemas.OrderOut])
def list_orders(status: Optional[str] = None, channel: Optional[str] = None,
                q: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Order).order_by(models.Order.created_at.desc())
    if status and status != "all":
        query = query.filter(models.Order.status == status)
    if channel and channel != "all":
        query = query.filter(models.Order.channel == channel)
    if q:
        like = f"%{q}%"
        query = query.filter(models.Order.ref.ilike(like) | models.Order.customer.ilike(like))
    return query.all()


@app.get("/api/orders/{order_id}", response_model=schemas.OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    o = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not o:
        raise HTTPException(404, "Commande introuvable")
    return o


@app.post("/api/orders", response_model=schemas.OrderOut)
def create_order(payload: schemas.OrderIn, db: Session = Depends(get_db)):
    if not payload.items:
        raise HTTPException(400, "Le panier est vide")

    order = models.Order(
        ref="TMP",
        channel=payload.channel or "En ligne",
        mode=payload.mode,
        table_number=payload.table_number,
        customer=payload.customer or "Client",
        phone=payload.phone or "",
        payment_method=payload.payment_method,
        status="en_attente",
    )
    db.add(order)
    db.flush()
    order.ref = f"#CB-{1000 + order.id}"

    subtotal = 0
    for it in payload.items:
        dish = db.query(models.Dish).filter(models.Dish.id == it.dish_id).first()
        if not dish:
            continue
        subtotal += dish.price * it.qty
        db.add(models.OrderItem(order_id=order.id, dish_id=dish.id, name=dish.name,
                                price=dish.price, qty=it.qty))

    fee = 1500 if payload.mode == "Livraison" else 0
    order.subtotal = subtotal
    order.delivery_fee = fee
    order.total = subtotal + fee

    if payload.payment_method != "Espèces":
        order.paid = True
        order.invoice = f"FNE-2026-{order.id}"

    if payload.mode == "Sur place" and payload.table_number:
        t = db.query(models.Table).filter(models.Table.number == payload.table_number).first()
        if t:
            t.status = "busy"

    if order.customer and not order.customer.startswith("Table"):
        c = db.query(models.Client).filter(func.lower(models.Client.name) == order.customer.lower()).first()
        pts = int(order.total // 1000) * 10
        if c:
            c.orders_count += 1
            c.points += pts
            c.last_visit = date.today().isoformat()
            if order.phone:
                c.phone = order.phone
        else:
            db.add(models.Client(name=order.customer, phone=order.phone or "—",
                                 orders_count=1, points=pts,
                                 last_visit=date.today().isoformat()))

    db.commit()
    db.refresh(order)
    return order


@app.patch("/api/orders/{order_id}/status", response_model=schemas.OrderOut)
def update_order_status(order_id: int, payload: schemas.OrderStatusIn, db: Session = Depends(get_db)):
    o = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not o:
        raise HTTPException(404, "Commande introuvable")
    o.status = payload.status
    db.commit()
    db.refresh(o)
    return o


@app.post("/api/orders/{order_id}/pay", response_model=schemas.OrderOut)
def pay_order(order_id: int, db: Session = Depends(get_db)):
    o = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not o:
        raise HTTPException(404, "Commande introuvable")
    o.paid = True
    o.invoice = f"FNE-2026-{o.id}"
    o.status = "livree" if o.mode == "Livraison" else "servie"
    db.commit()
    db.refresh(o)
    return o


@app.patch("/api/orders/{order_id}/driver", response_model=schemas.OrderOut)
def assign_driver(order_id: int, payload: schemas.DriverIn, db: Session = Depends(get_db)):
    o = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not o:
        raise HTTPException(404, "Commande introuvable")
    o.driver = payload.driver
    db.commit()
    db.refresh(o)
    return o


# ------------------------------------------------------------------ KITCHEN
@app.get("/api/kitchen", response_model=List[schemas.OrderOut])
def kitchen(db: Session = Depends(get_db)):
    return (db.query(models.Order)
            .filter(models.Order.status.in_(["en_attente", "en_cuisine", "prete"]))
            .order_by(models.Order.created_at).all())


# ------------------------------------------------------------------ STOCK
@app.get("/api/stock", response_model=List[schemas.StockOut])
def list_stock(db: Session = Depends(get_db)):
    return db.query(models.StockItem).order_by(models.StockItem.id).all()


@app.post("/api/stock/{item_id}/entry", response_model=schemas.StockOut)
def stock_entry(item_id: int, payload: schemas.StockEntryIn, db: Session = Depends(get_db)):
    it = db.query(models.StockItem).filter(models.StockItem.id == item_id).first()
    if not it:
        raise HTTPException(404, "Article de stock introuvable")
    it.qty = (it.qty or 0) + payload.qty
    it.status = "normal" if it.qty >= it.min_qty else "bas"
    db.commit()
    db.refresh(it)
    return it


# ------------------------------------------------------------------ CLIENTS
@app.get("/api/clients", response_model=List[schemas.ClientOut])
def list_clients(db: Session = Depends(get_db)):
    return db.query(models.Client).order_by(models.Client.points.desc()).all()


# ------------------------------------------------------------------ DELIVERIES
@app.get("/api/deliveries", response_model=List[schemas.OrderOut])
def deliveries(db: Session = Depends(get_db)):
    return (db.query(models.Order)
            .filter(models.Order.mode == "Livraison")
            .order_by(models.Order.created_at.desc()).all())


# ------------------------------------------------------------------ CASH
@app.get("/api/cash")
def cash(db: Session = Depends(get_db)):
    today = date.today()
    paid = db.query(models.Order).filter(models.Order.paid == True).all()  # noqa: E712
    todays = [o for o in paid if o.created_at.date() == today]
    total = sum(o.total for o in todays)
    by = lambda m: sum(o.total for o in todays if o.payment_method == m)  # noqa: E731
    especes, wave, orange, carte = by("Espèces"), by("Wave"), by("Orange Money"), by("Carte")
    mobile = wave + orange
    pct = lambda v: round(v / total * 100) if total else 0  # noqa: E731
    recent = sorted(todays, key=lambda o: o.created_at, reverse=True)[:10]
    return {
        "total": total,
        "especes": especes, "mobile": mobile, "carte": carte,
        "especes_pct": pct(especes), "mobile_pct": pct(mobile), "carte_pct": pct(carte),
        "recent": [{"ref": o.ref, "total": o.total, "payment_method": o.payment_method,
                    "invoice": o.invoice} for o in recent],
    }


# ------------------------------------------------------------------ DASHBOARD
@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    today = date.today()
    yesterday = today - timedelta(days=1)
    all_orders = db.query(models.Order).order_by(models.Order.created_at.desc()).all()
    valid = [o for o in all_orders if o.status != "annulee"]
    todays = [o for o in valid if o.created_at.date() == today]
    yests = [o for o in valid if o.created_at.date() == yesterday]

    ca_today = sum(o.total for o in todays)
    ca_yest = sum(o.total for o in yests)
    ca_delta = round((ca_today - ca_yest) / ca_yest * 100) if ca_yest else 0

    tables = db.query(models.Table).all()
    occupied = sum(1 for t in tables if t.status in ("busy", "booked"))

    stock_alerts = (db.query(models.StockItem)
                    .filter(models.StockItem.status.in_(["critique", "bas", "attente"])).all())

    dishes_by_id = {d.id: d for d in db.query(models.Dish).all()}
    cat_totals = {}
    for o in todays:
        for it in o.items:
            dish = dishes_by_id.get(it.dish_id)
            name = dish.category.name if dish and dish.category else "Autres"
            cat_totals[name] = cat_totals.get(name, 0) + it.price * it.qty
    total_cat = sum(cat_totals.values()) or 1
    categories = sorted(
        [{"name": k, "pct": round(v / total_cat * 100)} for k, v in cat_totals.items()],
        key=lambda x: -x["pct"]
    )

    recent_source = todays if todays else valid
    recent = [{
        "id": o.id, "ref": o.ref,
        "customer": ("Table " + o.table_number) if o.table_number else o.customer,
        "created_at": o.created_at.isoformat(), "total": o.total, "status": o.status,
    } for o in recent_source[:4]]

    events = []
    for o in all_orders[:4]:
        sub = o.mode + (f" · Table {o.table_number}" if o.table_number else "") + f" · {o.customer}"
        events.append({"ts": o.created_at,
                       "text": f"Commande {o.ref} — {ORDER_LABELS.get(o.status, o.status)}",
                       "sub": sub})
    for r in db.query(models.Reservation).order_by(models.Reservation.created_at.desc()).limit(3).all():
        events.append({"ts": r.created_at,
                       "text": f"Nouvelle réservation — {r.people} personnes ({r.name})",
                       "sub": f"{r.date} · {r.time}"})
    events.sort(key=lambda e: e["ts"], reverse=True)

    return {
        "date": fr_date(today),
        "ca_today": ca_today, "ca_delta_pct": ca_delta,
        "orders_today": len(todays), "orders_delta": len(todays) - len(yests),
        "tables_occupied": occupied, "tables_total": len(tables),
        "alerts_count": len(stock_alerts),
        "alerts": [{"ingredient": s.ingredient, "qty": s.qty, "unit": s.unit,
                    "min": s.min_qty, "status": s.status} for s in stock_alerts],
        "recent_orders": recent,
        "categories": categories,
        "activity": [{"text": e["text"], "time": ago(e["ts"])} for e in events[:5]],
    }


# ------------------------------------------------------------------ REPORTS
@app.get("/api/reports/weekly")
def weekly_report(db: Session = Depends(get_db)):
    today = date.today()
    valid = [o for o in db.query(models.Order).all() if o.status != "annulee"]
    days = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        ds = [o for o in valid if o.created_at.date() == d]
        days.append({"label": FR_DAYS_SHORT[d.weekday()],
                     "ca": sum(o.total for o in ds), "count": len(ds)})
    panier = (sum(o.total for o in valid) / len(valid)) if valid else 0
    return {"days": days, "panier_moyen": round(panier), "total_orders": len(valid)}


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "LA CASE BLEUE"}


# ------------------------------------------------------------------ AUTH
def _hash_pw(pw: str) -> str:
    return hashlib.sha256(("lacasebleue$" + pw).encode()).hexdigest()


@app.post("/api/auth/register", response_model=schemas.AuthOut)
def register(payload: schemas.AuthRegisterIn, db: Session = Depends(get_db)):
    email = (payload.email or "").strip().lower()
    name = (payload.name or "").strip()
    if not email or not name or len(payload.password) < 8:
        raise HTTPException(400, "Nom, e-mail et mot de passe (8 car. min.) obligatoires")
    if db.query(models.User).filter(models.User.email == email).first():
        raise HTTPException(409, "Un compte existe déjà avec cet e-mail")
    u = models.User(
        name=name,
        email=email,
        password_hash=_hash_pw(payload.password),
        role="user",  # jamais admin via l'inscription publique
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@app.post("/api/auth/login", response_model=schemas.AuthOut)
def login(payload: schemas.AuthLoginIn, db: Session = Depends(get_db)):
    email = (payload.email or "").strip().lower()
    u = db.query(models.User).filter(models.User.email == email).first()
    if not u or u.password_hash != _hash_pw(payload.password):
        raise HTTPException(401, "E-mail ou mot de passe incorrect")
    return u


# ------------------------------------------------------------------ TESTS (dashboard)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TESTS_RESULTS_FILE = os.path.join(PROJECT_ROOT, "tests", "results.json")
_TESTS_RUN_LOCK = _asyncio.Lock()


@app.get("/api/tests/results")
def tests_results():
    if not os.path.isfile(TESTS_RESULTS_FILE):
        raise HTTPException(404, "Aucun résultat. Lancez : pytest")
    try:
        with open(TESTS_RESULTS_FILE, encoding="utf-8") as f:
            return _json.load(f)
    except Exception as e:
        raise HTTPException(500, f"Lecture impossible : {e}")


@app.post("/api/tests/run")
async def tests_run():
    if _TESTS_RUN_LOCK.locked():
        raise HTTPException(409, "Des tests sont déjà en cours")
    async with _TESTS_RUN_LOCK:
        try:
            proc = await _asyncio.create_subprocess_exec(
                _sys.executable, "-m", "pytest", "-q",
                cwd=PROJECT_ROOT,
                stdout=_asyncio.subprocess.PIPE,
                stderr=_asyncio.subprocess.PIPE,
            )
            try:
                out, err = await _asyncio.wait_for(proc.communicate(), timeout=180)
            except _asyncio.TimeoutError:
                proc.kill()
                raise HTTPException(504, "Tests annulés (> 3 min)")
            return {
                "ok": proc.returncode == 0,
                "exit_code": proc.returncode,
                "stdout": out.decode(errors="replace")[-3000:],
                "stderr": err.decode(errors="replace")[-1500:],
            }
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(500, str(e))

@app.get("/tests-dashboard.html", response_class=HTMLResponse)
@app.get("/tests-dashboard", response_class=HTMLResponse)
def tests_dashboard_page():
    return HTMLResponse(content=DASHBOARD_HTML, headers={"Cache-Control": "no-cache"})
# ------------------------------------------------------------------ FRONTEND STATIQUE
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Frontend"))
if os.path.isdir(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")