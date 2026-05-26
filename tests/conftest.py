import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import InMemoryStorage, RoomManager


@pytest.fixture
def client() -> TestClient:
    app.state.storage = InMemoryStorage()
    app.state.room_manager = RoomManager()
    return TestClient(app)


@pytest.fixture
def user_headers() -> dict[str, str]:
    return {"X-User-Id": "1", "X-User-Role": "user"}


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"X-User-Id": "2", "X-User-Role": "admin"}


@pytest.fixture
def user_b_headers() -> dict[str, str]:
    return {"X-User-Id": "3", "X-User-Role": "user"}
