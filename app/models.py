from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ConsentRequest(BaseModel):
    consent_version: str = Field(min_length=1)
    accepted: bool


class Profile(BaseModel):                          # NEW: nested object
    model_config = ConfigDict(extra="forbid")
    profile_id: str


class IntakeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile: Profile                               # CHANGED: was profile_id: str
    cycle_regular: bool | None = None
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    stress_level: Literal["low", "moderate", "high"] | None = None


class ScoreResult(BaseModel):
    profile_id: str
    score_version: str
    tier: Literal["T1", "T2", "T3", "T4"]
    score: int = Field(ge=0, le=100)