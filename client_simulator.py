"""Synthetic client for the assessment. Run after starting the API."""

import base64
import hashlib
import hmac
import json
import os
import urllib.error
import urllib.request


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
SECRET = os.getenv("AUTH_SECRET", "local-assessment-secret")


def token() -> str:
    # Compare these claims with the verifier before assuming the verifier or client is correct.
    payload = {"sub": "synthetic-user-001", "issuer": "hued-assessment"}
    segment = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    signature = hmac.new(SECRET.encode(), segment.encode(), hashlib.sha256).hexdigest()
    return f"{segment}.{signature}"


def post(path: str, body: dict) -> tuple[int, dict]:
    request = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


if __name__ == "__main__":
    print("consent", post("/consent", {"consent_version": "v1", "accepted": True}))
    print(
        "intake",
        post(
            "/intake",
            {
                "profile": {"profile_id": "profile-001"},
                "cycle_regular": False,
                "sleep_hours": 5.5,
                "stress_level": "moderate",
            },
        ),
    )

