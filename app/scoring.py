"""Synthetic deterministic scorer. This is not HUED Mamas FRS logic."""


def compute_score(intake: dict) -> dict:
    score = 70
    if intake.get("cycle_regular") is False:
        score -= 12
    if intake.get("sleep_hours") is not None and intake["sleep_hours"] < 6:
        score -= 8
    if intake.get("stress_level") == "high":
        score -= 10
    score = max(0, min(100, score))
    tier = "T1" if score >= 75 else "T2" if score >= 55 else "T3" if score >= 35 else "T4"
    return {
        "profile_id": intake["profile_id"],
        "score_version": "SYNTHETIC-1.0",
        "tier": tier,
        "score": score,
    }

