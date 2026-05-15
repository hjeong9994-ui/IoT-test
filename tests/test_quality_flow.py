from fastapi.testclient import TestClient
from app.api.main import app


def test_create_application():
    client = TestClient(app)
    res = client.post("/applications", data={"application_id": "A-1", "biz_type": "신규", "owner_type": "개인/개인사업자"})
    assert res.status_code == 200
    assert res.json()["status"] == "DRAFT"
