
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


def sample_enquiry():
    return {
        "name": "Ananya Sharma",
        "company": "BrightTech Solutions",
        "email": "ananya@example.com",
        "requirement": "We need AI automation solutions.",
        "opted_in": True
    }


def create_enquiry(client):
    response = client.post("/enquiries", json=sample_enquiry())
    return response.json()["enquiry_id"]


# 1. Home API
def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "Running"


# 2. Create enquiry
def test_create_enquiry(client):
    response = client.post("/enquiries", json=sample_enquiry())
    assert response.status_code == 200
    assert response.json()["enquiry_id"] == 1


# 3. Consent validation
def test_consent_required(client):
    data = sample_enquiry()
    data["opted_in"] = False

    response = client.post("/enquiries", json=data)
    assert response.status_code == 400


# 4. Invalid email
def test_invalid_email(client):
    data = sample_enquiry()
    data["email"] = "invalid-email"

    response = client.post("/enquiries", json=data)
    assert response.status_code == 422


# 5. Generate pitch
def test_generate_pitch(client):
    enquiry_id = create_enquiry(client)

    response = client.post(
        f"/enquiries/{enquiry_id}/generate-pitch"
    )

    assert response.status_code == 200
    assert "BrightTech Solutions" in response.json()["pitch"]
    assert response.json()["approval_status"] == "Pending"


# 6. Approve pitch
def test_approve_pitch(client):
    enquiry_id = create_enquiry(client)

    client.post(f"/enquiries/{enquiry_id}/generate-pitch")

    response = client.post(f"/pitches/{enquiry_id}/approve")

    assert response.status_code == 200
    assert response.json()["approval_status"] == "Approved"


# 7. Reject pitch
def test_reject_pitch(client):
    enquiry_id = create_enquiry(client)

    client.post(f"/enquiries/{enquiry_id}/generate-pitch")

    response = client.post(f"/pitches/{enquiry_id}/reject")

    assert response.status_code == 200
    assert response.json()["approval_status"] == "Rejected"


# 8. Enquiry history
def test_get_enquiries(client):
    create_enquiry(client)

    response = client.get("/enquiries")

    assert response.status_code == 200
    assert response.json()["total_enquiries"] == 1


# 9. Generate pitch for nonexistent enquiry
def test_generate_pitch_not_found(client):
    response = client.post("/enquiries/999/generate-pitch")
    assert response.status_code == 404


# 10. Approve without generating pitch
def test_approve_without_pitch(client):
    enquiry_id = create_enquiry(client)

    response = client.post(f"/pitches/{enquiry_id}/approve")

    assert response.status_code == 400


# 11. Reject without generating pitch
def test_reject_without_pitch(client):
    enquiry_id = create_enquiry(client)

    response = client.post(f"/pitches/{enquiry_id}/reject")

    assert response.status_code == 400


# 12. Approve an already approved pitch
def test_approve_twice(client):
    enquiry_id = create_enquiry(client)

    client.post(f"/enquiries/{enquiry_id}/generate-pitch")
    client.post(f"/pitches/{enquiry_id}/approve")

    response = client.post(f"/pitches/{enquiry_id}/approve")

    assert response.status_code == 400
