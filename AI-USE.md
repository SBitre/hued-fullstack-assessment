# AI-USE

Disclosure of AI tool usage, per the assessment instructions. Disclosure does
not reduce score; this is a complete and honest account.

## Tool
- Claude (Anthropic), used interactively during the assessment.

## Where it was used
1. **Baseline interpretation** — to reason about why all three baseline test
   failures returned 401 and what that implied about fix ordering.
2. **Defect diagnosis** — to locate the three defects (auth claim mismatch,
   nested intake contract, missing scoring trigger) against
   `docs/API_CONTRACT.md` and `docs/EXPECTED_FLOW.md`.
3. **Fix drafting** — to draft the one-line auth fix, the nested `Profile`
   model plus explicit flatten, and the synchronous scoring trigger with
   failure handling.
4. **Test drafting** — to draft the four failure-condition tests and the
   idempotency test, including the `monkeypatch` approach for the scoring-failure
   case.
5. **Documentation** — to draft BASELINE.md, DECISIONS.md, RUNBOOK.md, and this
   file.

## Material outputs adopted
- The auth claim fix (`subject` -> `sub`).
- The nested `Profile` model and explicit `profile_id` flatten in the route.
- The synchronous scoring trigger and the try/except that returns a clean 500.
- `tests/test_failure_conditions.py`.
- The document drafts, reviewed and edited before inclusion.

## Verification performed
- Ran `python -m pytest -q` after each change and confirmed the expected
  progression: 3 -> 4 -> 6 -> 11 passing, reading each intermediate failure to
  confirm the diagnosis rather than accepting green as proof.
- Verified secrets hygiene independently with `git ls-files` (only
  `.env.example` tracked) and log hygiene with a search of all `logger.` calls
  (only `profile_id` emitted).
- Confirmed each fix corresponds to a distinct, isolated Git commit.
- Reviewed all AI-drafted code and prose for correctness and defensibility;
  nothing was adopted that I cannot explain.
