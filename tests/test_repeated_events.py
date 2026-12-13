from fastapi.testclient import TestClient
import app.main as main


def test_repeated_enquiry_events(tmp_path, monkeypatch):
    test_file = tmp_path / "test_enquiries.json"
    test_file.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(main, "DATA_FILE", test_file)

    data = {
        "name": "Ananya Sharma",
        "company": "BrightTech Solutions",
        "email": "ananya@example.com",
        "requirement": "We need AI automation solutions.",
        "opted_in": True
    }

    with TestClient(main.app) as client:
        first = client.post("/enquiries", json=data)
        second = client.post("/enquiries", json=data)

        assert first.status_code == 200
        assert second.status_code == 200

        history = client.get("/enquiries").json()
        assert history["total_enquiries"] == 2
