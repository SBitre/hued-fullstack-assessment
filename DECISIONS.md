# DECISIONS

Assumptions, contract decisions, security choices, tradeoffs, known limitations,
and next responsible steps. Scope was kept to the three known defects plus the
required tests and hygiene; no features were added beyond that.

## Defect 1 — Authentication (identity claim mismatch)
- **Observed:** every valid request returned 401 ("Missing user identity").
- **Root cause:** `verify_token` read the identity from a claim named `subject`,
  but the client token and `docs/API_CONTRACT.md` both use the standard `sub`
  claim.
- **Who owns the contract:** the API contract defines `sub` as the identity
  claim, so the **verifier was wrong**, not the client.
- **Fix:** read `payload.get("sub")`. One line. Signature verification and issuer
  verification were correct and were left unchanged.
- **Why this is not an auth bypass:** the token is still fully validated —
  signature (HMAC), issuer, and a required non-empty identity. The fix corrects
  *which* claim holds the identity; it does not weaken or skip any check.

## Defect 2 — Intake contract (nested identifier mismatch)
- **Observed:** valid intake payloads returned 422 after auth was fixed.
- **Root cause:** the contract and all synthetic cases send
  `{"profile": {"profile_id": ...}}` (nested), but `IntakeRequest` expected a
  flat top-level `profile_id`.
- **Who owns the contract:** the API contract is the approved client-facing
  payload, so **the model was changed to match the contract**, not the reverse.
- **Fix:** introduced a nested `Profile` model and `IntakeRequest.profile:
  Profile`. `extra="forbid"` was **kept** on both models, because the contract
  requires that unknown fields are not silently accepted.
- **Avoiding silent data loss/reshaping:** the wire contract remains nested. When
  persisting, `profile_id` is flattened **explicitly** in the route
  (`intake["profile"]["profile_id"]`) and stored alongside the original nested
  structure, so nothing is dropped or silently reshaped. The storage layer and
  the scorer keep their simple flat contract.

## Defect 3 — Integration gap (intake did not trigger scoring)
- **Observed:** successful intake stored data but `GET /scores/{id}` returned 404.
- **Root cause:** `submit_intake` never called the scorer, so `SCORES` stayed
  empty.
- **Fix:** after a valid intake is stored, the deterministic scorer is called
  **exactly once** and the result persisted.
- **Sync vs. event-driven — decision: synchronous.** Justified against the
  criteria in `docs/EXPECTED_FLOW.md`:
  - *Reliability:* one in-process path with no queue that can drop or
    double-deliver.
  - *Observability:* the score exists when the call returns, or the request
    fails visibly.
  - *Idempotency:* the scorer is pure and keyed by `profile_id`; re-submitting a
    profile overwrites deterministically (see idempotency test).
  - *Time box / scope:* the doc explicitly forbids adding external cloud
    infrastructure; an event abstraction would add moving parts with no benefit
    at this scope.

## Scoring failure handling
- The scorer call is wrapped so a failure returns a clean **500 "Scoring
  failed"** and logs only `profile_id` — never raw health inputs, tokens, or the
  exception detail. This satisfies both the "scoring failure" test condition and
  the log-hygiene requirement.

## Security choices
- **Secrets:** `.env` is gitignored and is **not** tracked (verified with
  `git ls-files`). Only `.env.example` with placeholder values is committed.
- **Config default:** `app/config.py` provides a local dev default for
  `AUTH_SECRET`. This is intentional for local assessment runs; in a real
  deployment the secret would be required from the environment with no fallback.
- **Log hygiene:** all logging emits only `profile_id`. Verified every `logger.`
  call in `app/`.
- **Authorization boundary:** `GET /scores/{id}` returns 403 when a caller
  requests a profile that belongs to another user; 404 when no score exists.

## Assumptions
- The synthetic scorer and cases define expected scores; no clinical logic was
  added.
- In-memory stores (`dict`) are acceptable for this bounded assessment; they are
  not persistent across restarts.

## Known limitations / next responsible steps
- **Persistence:** stores are in-memory; a real system needs a datastore.
- **Token expiry:** the synthetic token has no expiry claim; "expired auth" is
  covered conceptually by the invalid-token path. A real verifier would check
  `exp`.
- **Config default secret:** remove the `config.py` fallback and require the
  secret from the environment in any non-local deployment.
- **Concurrency:** last-write-wins on duplicate submissions; acceptable given the
  pure, deterministic scorer, but worth an explicit idempotency key in a real
  system.

## State honesty (implemented vs. tested vs. integrated vs. deployed)
- Implemented and **tested** (11 passing tests): auth, intake contract, scoring
  trigger, four failure conditions, idempotency.
- **Integrated** end-to-end locally via the test client and `client_simulator.py`.
- **Not deployed** and **not production-ready**: in-memory storage, dev config
  default, and no token expiry are the blockers listed above.
