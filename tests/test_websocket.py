import pytest
from fastapi.testclient import TestClient


def test_websocket_connect(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        data = ws.receive_json()
        assert data["type"] == "system"
        assert data["room_id"] == "python"
        assert "alice" in data["text"]


def test_websocket_echo(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # system join message
        ws.send_json({"type": "message", "text": "Hello!"})
        data = ws.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "Hello!"
        assert data["username"] == "alice"


def test_websocket_broadcast(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()  # alice join
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            # bob receives alice's join + his own join
            data = ws2.receive_json()
            # alice receives bob's join
            _ = ws1.receive_json()

            ws1.send_json({"type": "message", "text": "Hi from alice"})
            data = ws2.receive_json()
            assert data["type"] == "message"
            assert data["text"] == "Hi from alice"
            assert data["username"] == "alice"


def test_websocket_room_isolation(client: TestClient):
    with client.websocket_connect("/ws/rooms/roomA?username=alice") as ws_a:
        ws_a.receive_json()
        with client.websocket_connect("/ws/rooms/roomB?username=bob") as ws_b:
            ws_b.receive_json()

            ws_a.send_json({"type": "message", "text": "Only room A"})

            # alice should get her own message back
            data = ws_a.receive_json()
            assert data["type"] == "message"
            assert data["text"] == "Only room A"


def test_websocket_message_too_long(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        long_text = "x" * 301
        ws.send_json({"type": "message", "text": long_text})
        data = ws.receive_json()
        assert data["type"] == "error"
        assert "too long" in data["detail"]


def test_websocket_users_list_after_disconnect(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()

        resp = client.get("/rooms/python/users")
        assert resp.status_code == 200
        data = resp.json()
        assert "alice" in data["users"]

    resp = client.get("/rooms/python/users")
    data = resp.json()
    assert "alice" not in data["users"]


def test_websocket_missing_username(client: TestClient):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python?username=") as ws:
            pass
