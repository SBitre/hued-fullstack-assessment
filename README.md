# HUED Mamas Full-Stack Assessment Starter

This repository is a synthetic hiring exercise. It contains no HUED Mamas production code, scoring logic, credentials, or health data.

## Scenario

Three contributors separately created an authentication helper, intake API, and deterministic scorer. Local component checks pass, but the supplied end-to-end contract is broken:

1. The simulated client receives `401 Unauthorized`.
2. If authentication is bypassed, the intake payload receives `422 Unprocessable Entity`.
3. If the payload is manually reshaped, intake is stored but scoring is never triggered.

Do not treat this list as a diagnosis. Establish your own baseline and record evidence before editing.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
pytest -q
uvicorn app.main:app --reload
```

In another terminal:

```bash
python client_simulator.py
```

## Supplied contracts

- `docs/API_CONTRACT.md`
- `docs/EXPECTED_FLOW.md`
- `synthetic_cases/`

## Candidate output

Follow the separate candidate assessment. Do not delete failing tests merely to make the suite green. You may replace or extend tests when you document why the original assertion was wrong.

