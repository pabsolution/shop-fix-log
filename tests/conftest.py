import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "shop_fix_log.db"
    monkeypatch.setenv("SHOP_FIX_LOG_DB", str(path))
    monkeypatch.setenv("SHOP_FIX_LOG_SEED", "0")
    return path


@pytest.fixture
def client(db_path):
    with TestClient(create_app()) as test_client:
        yield test_client


@pytest.fixture
def seeded_client(tmp_path, monkeypatch):
    path = tmp_path / "seeded.db"
    monkeypatch.setenv("SHOP_FIX_LOG_DB", str(path))
    monkeypatch.setenv("SHOP_FIX_LOG_SEED", "1")
    with TestClient(create_app()) as test_client:
        yield test_client


def sample_issue(**overrides):
    payload = {
        "title": "Card machine frozen",
        "category": "card_machine",
        "priority": "high",
        "reporter_name": "Maya Chen",
        "description": "The card machine froze during a contactless payment at the counter.",
    }
    payload.update(overrides)
    return payload
