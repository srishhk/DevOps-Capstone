import os
import tempfile
import pytest
from app.app import app


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.environ["DB_PATH"] = path
    os.environ["API_SIGNING_KEY"] = "test-meditrack-vault-key-v1"
    import app.app as mod
    mod.DB_PATH = path
    mod.FAULT_RATE = 0.0
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c
    if os.path.exists(path):
        os.remove(path)


def test_health_returns_up(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "UP"


def test_ready_probe(client):
    r = client.get("/ready")
    assert r.status_code == 200
    assert r.get_json()["ready"] is True


def test_index_has_secret_fingerprint_not_plaintext(client):
    r = client.get("/")
    assert r.status_code == 200
    body = r.get_json()
    assert len(body["secret_fingerprint"]) == 16
    assert "test-meditrack-vault-key-v1" not in r.get_data(as_text=True)


def test_create_and_list_triage_records(client):
    p = client.post("/api/records", json={"patient_id": "PAT-501", "department": "Cardiology", "heart_rate": 84, "severity": "MODERATE"})
    assert p.status_code == 201
    assert len(p.get_json()["integrity_tag"]) == 16
    g = client.get("/api/records")
    assert g.status_code == 200
    assert g.get_json()["count"] == 1


def test_validation_rejects_bad_payload(client):
    p = client.post("/api/records", json={"patient_id": "PAT-BAD"})
    assert p.status_code == 400


def test_prometheus_metrics_exposed(client):
    client.get("/health")
    m = client.get("/metrics")
    assert m.status_code == 200
    txt = m.get_data(as_text=True)
    assert "meditrack_http_requests_total" in txt
    assert "meditrack_records_total" in txt
