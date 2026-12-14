"""Tests unitaires — fonctions utilitaires de main.py."""
from datetime import date, datetime, timedelta
import hashlib
import pytest

from main import fr_date, ago, _hash_pw, ORDER_LABELS

pytestmark = pytest.mark.unit


class TestFrDate:
    def test_monday(self):
        assert fr_date(date(2026, 12, 14)) == "lundi 14 décembre 2026"

    def test_sunday(self):
        assert fr_date(date(2026, 12, 20)) == "dimanche 20 décembre 2026"

    def test_january_first(self):
        assert fr_date(date(2026, 1, 1)) == "jeudi 1 janvier 2026"

    def test_leap_february(self):
        s = fr_date(date(2024, 2, 29))
        assert "février" in s and "29" in s


class TestAgo:
    def test_just_now(self):
        assert ago(datetime.now()) == "À l'instant"

    def test_minutes(self):
        assert ago(datetime.now() - timedelta(minutes=5)) == "Il y a 5 minutes"

    def test_one_hour(self):
        assert ago(datetime.now() - timedelta(hours=1, minutes=5)) == "Il y a 1 heure"

    def test_many_hours(self):
        assert ago(datetime.now() - timedelta(hours=3, minutes=5)) == "Il y a 3 heures"

    def test_days(self):
        assert ago(datetime.now() - timedelta(days=2, hours=1)) == "Il y a 2 jours"

    def test_none(self):
        assert ago(None) == ""


class TestHashPassword:
    def test_deterministic(self):
        assert _hash_pw("admin") == _hash_pw("admin")

    def test_different(self):
        assert _hash_pw("a") != _hash_pw("b")

    def test_length(self):
        assert len(_hash_pw("test")) == 64

    def test_matches_manual_formula(self):
        expected = hashlib.sha256(b"lacasebleue$test").hexdigest()
        assert _hash_pw("test") == expected


class TestOrderLabels:
    def test_all_statuses_present(self):
        for k in ("en_attente", "en_cuisine", "prete", "servie", "livree", "annulee"):
            assert k in ORDER_LABELS
            assert isinstance(ORDER_LABELS[k], str)