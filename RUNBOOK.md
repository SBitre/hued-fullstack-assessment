# RUNBOOK

Instructions for a non-author to clone, configure, run, test, and verify the
system from a clean environment. Commands shown for Windows PowerShell; Bash
equivalents noted where they differ.

## 1. Prerequisites
- Python 3.11+ (developed and verified on 3.14.1)
- Git

## 2. Setup
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1        # Bash: source .venv/bin/activate
pip install -r requirements.txt
Copy-Item .env.example .env        # Bash: cp .env.example .env
```
`.env` holds local configuration only (`AUTH_SECRET`, `AUTH_ISSUER`,
`LOG_LEVEL`). It is gitignored and must never be committed.

## 3. Run the tests
```powershell
python -m pytest -q
```
Expected: **11 passed**.

> Note: use `python -m pytest` (not bare `pytest`) so the project root is on the
> import path. Bare `pytest` fails at collection with
> `ModuleNotFoundError: No module named 'app'`.

## 4. Run the service
```powershell
uvicorn app.main:app
```
The API listens on `http://127.0.0.1:8000`. Health check:
```powershell
curl http://127.0.0.1:8000/health
```

## 5. End-to-end verification
With the server running, in a second terminal (activate the venv there too):
```powershell
python client_simulator.py
```
Expected: `/consent` returns 201, `/intake` returns 201.

To verify the full flow including scoring, the sequence is:
1. `POST /consent` with `{"consent_version":"v1","accepted":true}` -> 201
2. `POST /intake` with `{"profile":{"profile_id":"profile-001"}, ...}` -> 201
3. `GET /scores/profile-001` -> 200 with
   `{"profile_id","score_version":"SYNTHETIC-1.0","tier","score"}`

## 6. Expected failure behavior (contract)
- Invalid/malformed authentication -> **401**
- Missing or unaccepted consent -> **409**
- Invalid request schema (unknown field / wrong shape) -> **422**
- Cross-user score access -> **403**
- Missing score -> **404**
- Scoring failure -> **500** ("Scoring failed"; no raw inputs leaked)

## 7. Docker (optional)
```powershell
docker compose up --build
```
Serves the API on port 8000 using the same `.env`.
