"""
Configuration pytest — LA CASE BLEUE
- utilise une base de test dédiée (dans le dossier temp)
- réinitialise les tables transactionnelles avant chaque test
- fournit les fixtures communes (client, admin, plat, table, etc.)
"""
import os
import sys
import tempfile
from pathlib import Path

# 1. Base de test AVANT tout import du backend
TEST_DB_NAME = "la_case_bleue_test.db"
TEST_DB_PATH = Path(tempfile.gettempdir()) / TEST_DB_NAME
if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()
os.environ["DB_NAME"] = TEST_DB_PATH.as_posix()

# 2. Ajouter backend/ au sys.path
ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))

import pytest                                    # noqa: E402
from fastapi.testclient import TestClient        # noqa: E402

from database import Base, engine, SessionLocal  # noqa: E402
import models                                    # noqa: E402
from main import app                             # noqa: E402
from seed import seed as seed_db, _ensure_default_admin, STOCK  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _bootstrap_db():
    """Crée le schéma et le jeu de démonstration une fois pour toute la session."""
    Base.metadata.create_all(bind=engine)
    seed_db(reset=True)
    yield
    engine.dispose()
    try:
        if TEST_DB_PATH.exists():
            TEST_DB_PATH.unlink()
    except Exception:
        pass


@pytest.fixture(autouse=True)
def _reset_transactional_tables(request):
    """
    Réinitialise les tables 'transactionnelles' avant chaque test.
    Les tests marqués @pytest.mark.unit sautent ce reset (rapides, pas d'I/O).
    """
    if "unit" in [m.name for m in request.node.iter_markers()]:
        yield
        return

    db = SessionLocal()
    try:
        db.query(models.OrderItem).delete()
        db.query(models.Order).delete()
        db.query(models.Reservation).delete()
        db.query(models.User).delete()
        db.query(models.StockItem).delete()          # ← reset du stock
        db.commit()

        # Réinsérer les stocks à l'état initial du seed
        for (ing, qty, unit, mn, st) in STOCK:
            db.add(models.StockItem(ingredient=ing, qty=qty,
                                    unit=unit, min_qty=mn, status=st))

        # Remettre les tables en état initial (seed)
        for t in db.query(models.Table).all():
            t.status = "free"
        for num, st in (("02", "busy"), ("03", "booked"), ("05", "busy"),
                        ("07", "busy"), ("08", "busy")):
            t = db.query(models.Table).filter(models.Table.number == num).first()
            if t:
                t.status = st
        db.commit()
    finally:
        db.close()

    # Recréer l'admin par défaut
    db = SessionLocal()
    try:
        _ensure_default_admin(db)
    finally:
        db.close()
    yield


@pytest.fixture
def client():
    """Client HTTP de test (sans réseau)."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db_session():
    """Session SQLAlchemy directe."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def admin_credentials():
    return {"email": "admin@lacasebleue.ci", "password": "Admin@2026!"}


@pytest.fixture
def admin_user(client, admin_credentials):
    r = client.post("/api/auth/login", json=admin_credentials)
    assert r.status_code == 200
    return r.json()


@pytest.fixture
def regular_user(client):
    payload = {"name": "Test User", "email": "test@example.com", "password": "Password123!"}
    r = client.post("/api/auth/register", json=payload)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.fixture
def sample_dish(client):
    r = client.get("/api/dishes?available=true")
    assert r.status_code == 200
    dishes = r.json()
    assert dishes, "Le seed doit contenir des plats"
    return dishes[0]


@pytest.fixture
def sample_table(client):
    r = client.get("/api/tables")
    free = [t for t in r.json() if t["status"] == "free"]
    assert free, "Il faut au moins une table libre dans le seed"
    return free[0]

# =====================================================================
# Hooks de rapport — génèrent tests/results.json à chaque session
# =====================================================================
import json as _json
import time as _time
from datetime import datetime as _datetime

_RESULTS_FILE = Path(__file__).resolve().parent / "results.json"
_TRACK = {
    "start": 0.0,
    "tests": [],
    "by_module": {},
    "by_marker": {},
    "seen": set(),
}
_MARKERS = {"unit", "integration", "functional", "load"}


def pytest_sessionstart(session):
    _TRACK["start"] = _time.time()
    _TRACK["tests"] = []
    _TRACK["by_module"] = {}
    _TRACK["by_marker"] = {}
    _TRACK["seen"] = set()


def _record_test(report, outcome):
    nodeid = report.nodeid
    if nodeid in _TRACK["seen"]:
        return
    _TRACK["seen"].add(nodeid)

    module = nodeid.split("::")[0].replace("\\", "/").split("/")[-1]
    markers = [k for k in report.keywords if k in _MARKERS]
    duration = float(getattr(report, "duration", 0.0) or 0.0)

    rec = {
        "nodeid": nodeid,
        "name": nodeid.split("::")[-1],
        "module": module,
        "outcome": outcome,
        "duration": round(duration, 4),
        "markers": markers,
    }
    if outcome == "failed" and report.longrepr:
        rec["error"] = str(report.longrepr)[:600]
    _TRACK["tests"].append(rec)

    mod = _TRACK["by_module"].setdefault(module, {
        "total": 0, "passed": 0, "failed": 0, "skipped": 0, "duration": 0.0,
    })
    mod["total"] += 1
    mod[outcome] += 1
    mod["duration"] = round(mod["duration"] + duration, 4)

    for m in markers:
        mk = _TRACK["by_marker"].setdefault(m, {
            "total": 0, "passed": 0, "failed": 0, "skipped": 0,
        })
        mk["total"] += 1
        mk[outcome] += 1


def pytest_runtest_logreport(report):
    if report.when == "call":
        _record_test(report, report.outcome)
    elif report.when == "setup" and report.outcome != "passed":
        _record_test(report, report.outcome)


def pytest_sessionfinish(session, exitstatus):
    duration = round(_time.time() - _TRACK["start"], 2)
    tests = _TRACK["tests"]
    summary = {
        "total": len(tests),
        "passed": sum(1 for t in tests if t["outcome"] == "passed"),
        "failed": sum(1 for t in tests if t["outcome"] == "failed"),
        "skipped": sum(1 for t in tests if t["outcome"] == "skipped"),
    }
    payload = {
        "timestamp": _datetime.now().isoformat(timespec="seconds"),
        "duration": duration,
        "exitstatus": exitstatus,
        "summary": summary,
        "by_marker": _TRACK["by_marker"],
        "by_module": _TRACK["by_module"],
        "tests": sorted(tests, key=lambda t: (t["module"], t["name"])),
    }
    try:
        _RESULTS_FILE.write_text(
            _json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(f"\n[report_hook] Résultats écrits → {_RESULTS_FILE}")
    except Exception as exc:
        print(f"\n[report_hook] Impossible d'écrire {_RESULTS_FILE}: {exc}")
