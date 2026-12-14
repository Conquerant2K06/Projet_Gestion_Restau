"""Tests unitaires — schémas Pydantic."""
import pytest
from pydantic import ValidationError

import schemas

pytestmark = pytest.mark.unit


class TestDishIn:
    def test_minimal(self):
        d = schemas.DishIn(name="Test", price=1000)
        assert d.name == "Test" and d.available is True

    def test_missing_name(self):
        with pytest.raises(ValidationError):
            schemas.DishIn(price=1000)

    def test_defaults(self):
        d = schemas.DishIn(name="X")
        assert d.description == "" and d.tag == ""


class TestOrderIn:
    def test_minimal(self):
        o = schemas.OrderIn(items=[{"dish_id": 1, "qty": 2}])
        assert o.mode == "Sur place" and len(o.items) == 1

    def test_empty_items(self):
        o = schemas.OrderIn(items=[])
        assert o.items == []


class TestAuthSchemas:
    def test_register(self):
        r = schemas.AuthRegisterIn(name="A", email="a@b.c", password="12345678")
        assert r.email == "a@b.c"

    def test_auth_out_default_role(self):
        out = schemas.AuthOut(id=1, name="A", email="a@b.c")
        assert out.role == "user"

    def test_auth_out_admin(self):
        out = schemas.AuthOut(id=1, name="A", email="a@b.c", role="admin")
        assert out.role == "admin"


class TestReservationIn:
    def test_minimal(self):
        r = schemas.ReservationIn(date="2026-12-20", time="20:00",
                                  name="Marie", phone="0700000000")
        assert r.people == 2 and r.service == "diner"

    def test_missing_required(self):
        with pytest.raises(ValidationError):
            schemas.ReservationIn(date="2026-12-20")