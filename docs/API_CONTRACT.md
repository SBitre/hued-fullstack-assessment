# Synthetic API Contract

This contract represents the approved client-facing payload for the assessment.

## Authentication

All protected endpoints receive `Authorization: Bearer <token>`. The token contains a stable user identity claim named `sub` and an issuer claim named `issuer`. The verifier must reject malformed tokens, invalid signatures, invalid issuers, and missing identities. A development bypass is not an acceptable solution.

## Consent

`POST /consent`

```json
{"consent_version": "v1", "accepted": true}
```

## Intake

`POST /intake`

```json
{
  "profile": {"profile_id": "profile-001"},
  "cycle_regular": false,
  "sleep_hours": 5.5,
  "stress_level": "moderate"
}
```

Unknown fields must not be silently accepted. The profile identifier must remain associated with the authenticated user.

## Score result

`GET /scores/{profile_id}` returns:

```json
{
  "profile_id": "profile-001",
  "score_version": "SYNTHETIC-1.0",
  "tier": "T2",
  "score": 50
}
```

The exact expected score is defined by the supplied synthetic scorer and cases. Do not introduce clinical logic.

