# ADR 0010: API v1, authentication, security and privacy

- Status: accepted (Stage 8, 2026-11-11); decisions 1, 2, 3 and 5 superseded by ADR 0012 (own accounts, 2026-11-30)
- Context: CLAUDE.md Steps 14-15; `docs/prompts/stage-8.md`.

## Decisions

1. **Firebase only, verified with firebase-admin.** Project `kundalipro`.
   The API issues no credentials. A service account is *not* needed to
   verify ID tokens (Google's public keys); it is used only by
   `scripts/set_role.py`, revocation checks and deleting the Firebase user on
   account deletion. Its path comes from `KUNDALI_FIREBASE_CREDENTIALS`; the
   file never enters the repository (`.gitignore` patterns, tested).
2. **Roles from one custom claim**, `role` = `tester` | `admin`. Claims are
   the source of truth; `users.roles` mirrors them for reporting.
3. **Users are created on the first authenticated call** (atomic
   insert-on-conflict). Only the Firebase uid is stored; email, phone and
   display name are never read.
4. **Local development** keeps shortcuts (`X-Dev-User`, `X-Dev-Role`,
   `X-Console-Token`) only with `KUNDALI_ENV=dev`. Staging and prod accept
   Firebase tokens only. Reserved uid prefixes (`console:`, `import:`,
   `dev:`) are refused from tokens.
5. **The Test Console signs in with Firebase in staging** (email/password via
   the Identity Toolkit REST API, tester/admin claim checked with
   `GET /v1/me`); env logins remain for local development only.
6. **Tester endpoints are internal**: dev and staging only, 404 in prod.
   Admin endpoints exist everywhere and need the admin claim.
7. **Ownership errors are 404**, never 403, so ids cannot be probed.
8. **Public endpoints:** health, version, notices, generic horoscope and
   panchang (non-personal, CDN-cacheable). Place search needs sign-in.
9. **Account deletion is immediate and hard** (database cascades, cache
   registry per profile). Backups expire within 30 days; training snapshots
   are pruned after 30 days. Deletion returns `200` with
   `backups_purged_by` instead of the draft's `202 scheduled_for`.
10. **Admin rule edits apply live.** The weights in force (`live_weights`)
    are the admin's enabled/weight overrides plus the live learned model;
    `meta.ruleset_version` becomes the database version (`x.y.z+rN`) while an
    edit differs from the library.
11. **Caching:** weak ETags over `data` + versions + language (not
    `generated_at`); `private` for personal data, `public` for generic
    horoscopes, panchang and notices; `no-store` otherwise.
12. **Compression:** brotli preferred, gzip otherwise, for JSON/SVG ≥ 512 B
    (buffered, so ETags and lengths stay correct).
13. **Encryption keys:** AWS KMS envelope encryption in staging/prod (one
    KMS call at start-up; data key in memory only; rotation by key id);
    local key or dev key in development.
14. **Logs carry no personal data by construction:** route templates only;
    library log arguments and exception messages dropped; scrubbers as a
    second line; uvicorn access log off; SQL parameters hidden.
15. **Output guard:** the banned-phrase/health-wording list also runs on
    every prediction response at runtime.
16. **SDK:** Dart (Flutter, the app framework) generated with
    openapi-generator `v7.10.0` (`dart` generator) from a mechanically
    downgraded OpenAPI 3.0 copy; internal operations excluded.
17. **Dependency upgrades for security** (pip-audit): FastAPI 0.162 /
    Starlette 1.10, cryptography 50, Pillow 13, CairoSVG 2.9.1, Streamlit
    1.67, timezonefinder 9.2 (needed by cryptography 50 via cffi 2), pytest
    9.2, black 26, pre-commit 4.7. `virtualenv` (dev-only, via pre-commit)
    cannot reach its fixed version while MLflow 2.22 pins
    `packaging<25`: accepted until the MLflow upgrade (owner decision).

## Alternatives considered

- Our own JWT verification: rejected (firebase-admin handles key rotation
  and Firebase-specific claims).
- 403 for foreign ids: rejected (leaks existence).
- Soft deletion with a 30-day grace period: rejected for v1 (simpler, and
  the stronger privacy promise); the app asks for confirmation instead.
- `dart-dio` generator: needs `build_runner` code generation in the app;
  the plain `dart` generator compiles as is.
