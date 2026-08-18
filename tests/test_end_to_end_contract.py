import base64
import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from app.config import AUTH_SECRET
from app.main import app
from app.store import reset_store


client = TestClient(app)


def make_token(user_id="synthetic-user-001"):
    payload = {"sub": user_id, "issuer": "hued-assessment"}
    segment = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    signature = hmac.new(AUTH_SECRET.encode(), segment.encode(), hashlib.sha256).hexdigest()
    return f"{segment}.{signature}"


def auth(user_id="synthetic-user-001"):
    return {"Authorization": f"Bearer {make_token(user_id)}"}


def setup_function():
    reset_store()


def test_approved_end_to_end_contract():
    consent = client.post(
        "/consent", json={"consent_version": "v1", "accepted": True}, headers=auth()
    )
    assert consent.status_code == 201

    intake = client.post(
        "/intake",
        json={
            "profile": {"profile_id": "profile-001"},
            "cycle_regular": False,
            "sleep_hours": 5.5,
            "stress_level": "moderate",
        },
        headers=auth(),
    )
    assert intake.status_code == 201

    score = client.get("/scores/profile-001", headers=auth())
    assert score.status_code == 200
    assert score.json()["score_version"] == "SYNTHETIC-1.0"


def test_invalid_token_is_rejected():
    response = client.post(
        "/consent",
        json={"consent_version": "v1", "accepted": True},
        headers={"Authorization": "Bearer invalid.token"},
    )
    assert response.status_code == 401


def test_intake_requires_consent():
    response = client.post(
        "/intake",
        json={"profile": {"profile_id": "profile-002"}},
        headers=auth(),
    )
    assert response.status_code == 409


def test_cross_user_score_access_is_forbidden():
    # This test becomes meaningful once the end-to-end path is implemented.
    client.post("/consent", json={"consent_version": "v1", "accepted": True}, headers=auth())
    client.post(
        "/intake",
        json={"profile": {"profile_id": "profile-001"}},
        headers=auth(),
    )
    response = client.get("/scores/profile-001", headers=auth("synthetic-user-002"))
    assert response.status_code == 403

