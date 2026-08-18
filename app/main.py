import logging
from fastapi import Depends, FastAPI, HTTPException, status

from .auth import verify_token
from .models import ConsentRequest, IntakeRequest, ScoreResult
from .store import CONSENTS, INTAKES, SCORES


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("assessment-api")
app = FastAPI(title="Synthetic Fertility Readiness Assessment API")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/consent", status_code=status.HTTP_201_CREATED)
def record_consent(body: ConsentRequest, user_id: str = Depends(verify_token)) -> dict:
    CONSENTS[user_id] = body.model_dump()
    return {"status": "recorded", "consent_version": body.consent_version}


@app.post("/intake", status_code=status.HTTP_201_CREATED)
def submit_intake(body: IntakeRequest, user_id: str = Depends(verify_token)) -> dict:
    consent = CONSENTS.get(user_id)
    if not consent or consent.get("accepted") is not True:
        raise HTTPException(status_code=409, detail="Accepted consent is required")

    intake = body.model_dump()
    INTAKES[intake["profile_id"]] = {"user_id": user_id, **intake}
    logger.info("intake_stored profile_id=%s", intake["profile_id"])

    # Intentional integration gap: a successful intake is not connected to scoring.
    return {"status": "stored", "profile_id": intake["profile_id"]}


@app.get("/scores/{profile_id}", response_model=ScoreResult)
def get_score(profile_id: str, user_id: str = Depends(verify_token)) -> dict:
    score = SCORES.get(profile_id)
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")
    intake = INTAKES.get(profile_id)
    if not intake or intake.get("user_id") != user_id:
        raise HTTPException(status_code=403, detail="Not authorized for this profile")
    return score

