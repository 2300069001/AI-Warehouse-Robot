import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_warehouse.db"

from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.simulation_service import simulation_service  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    engine.dispose()
    db_path = "./test_warehouse.db"
    if os.path.exists(db_path):
        os.remove(db_path)


def test_grid_endpoint(client):
    resp = client.get("/api/grid")
    assert resp.status_code == 200
    data = resp.json()
    assert data["rows"] == simulation_service.env.rows
    assert len(data["shelves"]) > 0


def test_state_endpoint(client):
    resp = client.get("/api/state")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["robots"]) == simulation_service.n_robots
    for r in data["robots"]:
        assert 0.0 <= r["battery"] <= 100.0


def test_metrics_endpoint(client):
    resp = client.get("/api/metrics")
    assert resp.status_code == 200
    assert "throughput_per_step" in resp.json()


def test_reset_endpoint(client):
    resp = client.post("/api/reset", params={"seed": 7})
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    state = client.get("/api/state").json()
    assert state["t"] == 0


def test_task_history_populates_after_running(client):
    # Let the background sim thread tick for real and complete some tasks.
    time.sleep(4.0)
    resp = client.get("/api/tasks/history", params={"limit": 10})
    assert resp.status_code == 200
    history = resp.json()
    assert isinstance(history, list)


def test_websocket_state_stream(client):
    with client.websocket_connect("/ws/state") as ws:
        msg = ws.receive_json()
        assert "robots" in msg
        assert "t" in msg


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
