from fastapi.testclient import TestClient

from ai_architect_os.api.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_capabilities_disable_tools_by_default():
    response = client.get("/v1/capabilities")
    assert response.status_code == 200
    assert response.json()["tool_execution"] == "disabled_by_default"
