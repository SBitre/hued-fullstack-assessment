"""Synthetic token helper for the hiring exercise; not production authentication."""

import base64
import hashlib
import hmac
import json
from fastapi import Header, HTTPException

from .config import AUTH_ISSUER, AUTH_SECRET


def _decode(segment: str) -> dict:
    padding = "=" * (-len(segment) % 4)
    return json.loads(base64.urlsafe_b64decode(segment + padding))


def verify_token(authorization: str = Header(...)) -> str:
    try:
        scheme, token = authorization.split(" ", 1)
        payload_segment, supplied_signature = token.split(".", 1)
        payload = _decode(payload_segment)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Malformed token") from exc

    if scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required")

    expected_signature = hmac.new(
        AUTH_SECRET.encode(), payload_segment.encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, supplied_signature):
        raise HTTPException(status_code=401, detail="Invalid token signature")
    if payload.get("issuer") != AUTH_ISSUER:
        raise HTTPException(status_code=401, detail="Invalid token issuer")

    # Intentional contract defect: the supplied client token uses a different standard claim.
    user_id = payload.get("subject")
    if not user_id:
        raise HTTPException(status_code=401, detail="Missing user identity")
    return str(user_id)

