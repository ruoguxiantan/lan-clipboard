from fastapi.testclient import TestClient

from lan_clipboard.main import create_app


def test_health_endpoint_reports_ok():
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_clipboard_can_be_read_updated_and_cleared():
    client = TestClient(create_app())

    initial = client.get("/api/clipboard")
    updated = client.put("/api/clipboard", json={"text": "from phone"})
    cleared = client.delete("/api/clipboard")

    assert initial.json() == {"text": "", "revision": 0}
    assert updated.json() == {"text": "from phone", "revision": 1}
    assert cleared.json() == {"text": "", "revision": 2}


def test_token_protects_api_when_configured():
    client = TestClient(create_app(token="secret"))

    missing = client.get("/api/clipboard")
    present = client.get("/api/clipboard", headers={"X-Clipboard-Token": "secret"})

    assert missing.status_code == 401
    assert present.status_code == 200


def test_websocket_receives_current_state_and_updates():
    client = TestClient(create_app())

    with client.websocket_connect("/ws/clipboard") as websocket:
        assert websocket.receive_json() == {"text": "", "revision": 0}
        response = client.put("/api/clipboard", json={"text": "live"})
        assert response.status_code == 200
        assert websocket.receive_json() == {"text": "live", "revision": 1}

