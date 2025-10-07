
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ws_broadcast_on_create():
    with client.websocket_connect("/ws") as ws:
        welcome = ws.receive_json()
        assert welcome["type"] == "welcome"
        # create task
        r = client.post("/tasks", json={"id":"t1","title":"Hello","done":False})
        assert r.status_code in (200, 201)
        msg = ws.receive_json()
        assert msg["type"] == "task.created"
        assert msg["task"]["id"] == "t1"
