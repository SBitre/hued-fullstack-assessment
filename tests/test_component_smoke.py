from app.scoring import compute_score
from app.store import reset_store, snapshot


def test_scorer_is_deterministic():
    intake = {
        "profile_id": "profile-001",
        "cycle_regular": False,
        "sleep_hours": 5.5,
        "stress_level": "moderate",
    }
    assert compute_score(intake) == compute_score(intake)


def test_store_can_reset():
    reset_store()
    assert snapshot() == {"consents": {}, "intakes": {}, "scores": {}}

