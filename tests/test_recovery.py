import pytest
from fastapi.testclient import TestClient
import app.main as main


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_file = tmp_path / "test_enquiries.json"
    test_file.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(main, "DATA_FILE", test_file)

    with TestClient(main.app) as test_client:
        yield test_client


def test_invalid_event_then_recovery(client):
    invalid_data = {
        "name": "Ananya",
        "company": "BrightTech",
        "email": "wrong-email",
        "requirement": "Need automation",
        "opted_in": True
    }

    failed_response = client.post("/enquiries", json=invalid_data)
    assert failed_response.status_code == 422

    valid_data = {
        "name": "Ananya Sharma",
        "company": "BrightTech Solutions",
        "email": "ananya@example.com",
        "requirement": "We need AI automation solutions.",
        "opted_in": True
    }

    recovery_response = client.post("/enquiries", json=valid_data)
    assert recovery_response.status_code == 200
    assert recovery_response.json()["enquiry_id"] == 1
