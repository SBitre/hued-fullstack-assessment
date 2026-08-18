# Expected Flow and Boundaries

1. Verify authentication.
2. Record accepted consent for the authenticated user.
3. Validate and persist the intake for that same user.
4. Trigger the supplied deterministic scorer exactly once for the accepted intake.
5. Persist and return or retrieve the result.

The assessment accepts either a synchronous implementation or a small event abstraction. The choice must be justified against reliability, observability, idempotency, and the two-hour time box. Do not add external cloud infrastructure to the starter repository.

## Minimum failure behavior

- Invalid authentication: `401`
- Missing or unaccepted consent: `409`
- Invalid request contract: `422`
- Cross-user score access: `403`
- Missing score: `404`

