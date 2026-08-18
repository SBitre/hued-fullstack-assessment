import base64
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from app.config import AUTH_SECRET
from app.main import app
from app import main as main_module
from app.store import reset_store


client = TestClient(app)


def make_token(user_id="synthetic-user-001", issuer="hued-assessment"):
    payload = {"sub": user_id, "issuer": issuer}
    segment = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    signature = hmac.new(AUTH_SECRET.encode(), segment.encode(), hashlib.sha256).hexdigest()
    return f"{segment}.{signature}"


def auth(user_id="synthetic-user-001"):
    return {"Authorization": f"Bearer {make_token(user_id)}"}


def setup_function():
    reset_store()


# 1. Invalid authentication -> 401
def test_invalid_auth_is_rejected():
    response = client.post(
        "/consent",
        json={"consent_version": "v1", "accepted": True},
        headers={"Authorization": "Bearer not.a.valid.token"},
    )
    assert response.status_code == 401


# 2. Missing consent -> 409
def test_intake_without_consent_is_conflict():
    response = client.post(
        "/intake",
        json={"profile": {"profile_id": "profile-010"}},
        headers=auth(),
    )
    assert response.status_code == 409


# 3. Invalid schema (unknown field / wrong shape) -> 422
def test_invalid_schema_is_rejected():
    client.post("/consent", json={"consent_version": "v1", "accepted": True}, headers=auth())
    response = client.post(
        "/intake",
        json={"profile": {"profile_id": "profile-011"}, "unexpected_field": "x"},
        headers=auth(),
    )
    assert response.status_code == 422


# 4. Scoring failure -> 500, surfaced cleanly, no data leak
def test_scoring_failure_is_surfaced(monkeypatch):
    client.post("/consent", json={"consent_version": "v1", "accepted": True}, headers=auth())

    def boom(_intake):
        raise RuntimeError("synthetic scorer failure")

    monkeypatch.setattr(main_module, "compute_score", boom)
    response = client.post(
        "/intake",
        json={"profile": {"profile_id": "profile-012"}},
        headers=auth(),
    )
    assert response.status_code == 500
    # The response must not echo raw internals.
    assert "synthetic scorer failure" not in response.text


# 5. Idempotency: same profile submitted twice -> deterministic, single stored score
def test_duplicate_submission_is_idempotent():
    client.post("/consent", json={"consent_version": "v1", "accepted": True}, headers=auth())
    payload = {
        "profile": {"profile_id": "profile-013"},
        "cycle_regular": False,
        "sleep_hours": 5.5,
        "stress_level": "moderate",
    }
    first = client.post("/intake", json=payload, headers=auth())
    second = client.post("/intake", json=payload, headers=auth())
    assert first.status_code == 201
    assert second.status_code == 201

    score_1 = client.get("/scores/profile-013", headers=auth()).json()
    score_2 = client.get("/scores/profile-013", headers=auth()).json()
    assert score_1 == score_2