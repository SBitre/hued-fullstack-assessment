# BASELINE

Established on a clean environment **before** any code change, to record system
reality and evidence prior to editing.

## Environment
- OS: Windows
- Python: 3.14.1
- Isolation: virtualenv (`.venv`)
- Dependencies: installed from `requirements.txt`
- Config: `.env` created from `.env.example`

## Commands used
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m pytest -q
```

### Note on the documented test command
The README documents `pytest -q`. On this environment that failed at
**collection** with `ModuleNotFoundError: No module named 'app'`, because bare
`pytest` did not place the project root on the import path. Running
`python -m pytest -q` (which adds the current directory to `sys.path`) allowed
the suite to collect and run. This is an invocation detail, not an application
defect. Evidence captured in `baseline_pytest.txt`.

## Test baseline (unmodified starter)
Result: **3 failed, 3 passed.**

Failing:
- `test_approved_end_to_end_contract` — expected 201, got **401**
- `test_intake_requires_consent` — expected 409, got **401**
- `test_cross_user_score_access_is_forbidden` — expected 403, got **401**

Passing:
- `test_scorer_is_deterministic`
- `test_store_can_reset`
- `test_invalid_token_is_rejected`

## Interpretation
- **All three failures returned 401.** Three different behaviors were under test
  (success, consent conflict, cross-user authorization), yet every one failed at
  authentication. A single upstream authentication defect masked all downstream
  behavior, so **auth had to be fixed first** before the other symptoms could be
  observed through the tests.
- **`test_invalid_token_is_rejected` passing is diagnostic.** The verifier
  correctly rejects a bad token but wrongly rejects valid ones. That specific
  combination rules out "auth is entirely broken / misconfigured" and points to a
  narrow defect on the *valid-token* path — reading the wrong identity claim.
- The intake-contract defect (422) and the missing-score defect (404) were **not
  observable via tests at baseline** because auth failed first. They were
  identified by reading the code against `docs/API_CONTRACT.md` and
  `docs/EXPECTED_FLOW.md`, and confirmed by test only after the auth fix
  unblocked the request path.

## Client simulator baseline
Running `client_simulator.py` against the unmodified server returned **401** on
`POST /consent` (README symptom #1), consistent with the test baseline.

## Known warnings (no action)
- `DeprecationWarning: asyncio.iscoroutinefunction` originates inside FastAPI
  under Python 3.14, not in this codebase. No action taken.
