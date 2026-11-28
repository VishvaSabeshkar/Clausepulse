from fastapi.testclient import TestClient


def test_health_returns_ok(valid_env: dict[str, str]) -> None:
    # Imported here, after secrets are set: the app refuses to start without them
    from api.index import app

    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
