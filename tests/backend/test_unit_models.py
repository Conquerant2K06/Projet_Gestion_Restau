"""Tests unitaires — modèles SQLAlchemy (base SQLite en mémoire)."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
import models

pytestmark = pytest.mark.unit


@pytest.fixture
def memory_db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    yield db
    db.close()


class TestCategory:
    def test_create(self, memory_db):
        c = models.Category(name="Entrées")
        memory_db.add(c); memory_db.commit()
        assert c.id is not None

    def test_unique_name(self, memory_db):
        memory_db.add(models.Category(name="Entrées")); memory_db.commit()
        memory_db.add(models.Category(name="Entrées"))
        with pytest.raises(Exception):
            memory_db.commit()


class TestDish:
    def test_relationship(self, memory_db):
        c = models.Category(name="Desserts"); memory_db.add(c); memory_db.flush()
        d = models.Dish(name="Tiramisu", price=4500, category_id=c.id)
        memory_db.add(d); memory_db.commit()
        assert d.category.name == "Desserts"
        assert d in c.dishes


class TestOrder:
    def test_items_relationship(self, memory_db):
        o = models.Order(ref="#CB-9999", customer="Test")
        memory_db.add(o); memory_db.flush()
        memory_db.add(models.OrderItem(order_id=o.id, name="Plat", price=5000, qty=2))
        memory_db.commit()
        assert len(o.items) == 1 and o.items[0].name == "Plat"

    def test_cascade_delete(self, memory_db):
        o = models.Order(ref="#CB-9999", customer="Test")
        memory_db.add(o); memory_db.flush()
        memory_db.add(models.OrderItem(order_id=o.id, name="Plat", price=5000, qty=2))
        memory_db.commit()
        oid = o.id
        memory_db.delete(o); memory_db.commit()
        assert memory_db.query(models.OrderItem).filter_by(order_id=oid).count() == 0


class TestUser:
    def test_default_role(self, memory_db):
        u = models.User(name="Test", email="t@x.com", password_hash="h")
        memory_db.add(u); memory_db.commit()
        assert u.role == "user"

    def test_admin_role(self, memory_db):
        u = models.User(name="Admin", email="a@x.com", password_hash="h", role="admin")
        memory_db.add(u); memory_db.commit()
        assert u.role == "admin"