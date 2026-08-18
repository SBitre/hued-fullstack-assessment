from copy import deepcopy


CONSENTS: dict[str, dict] = {}
INTAKES: dict[str, dict] = {}
SCORES: dict[str, dict] = {}


def reset_store() -> None:
    CONSENTS.clear()
    INTAKES.clear()
    SCORES.clear()


def snapshot() -> dict:
    return deepcopy({"consents": CONSENTS, "intakes": INTAKES, "scores": SCORES})

