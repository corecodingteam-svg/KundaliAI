Read docs/BUILD_PROMPT.md and docs/PROGRESS.md. This is STAGE 8: the complete REST API v1 for our own Astro app, plus security and privacy. Stages 0-7, 3A and 7A are complete. The API is private (our own apps only, no billing, no plan tiers). Do only this stage. Before starting, save this exact prompt to docs/prompts/stage-8.md.

SETUP FROM ME
- Firebase project ID: <PASTE PROJECT ID HERE>
- Service-account JSON path: <PASTE PATH HERE, e.g. ~/secrets/firebase-kundali.json>. Load it from an environment variable; never copy it into the repo; add patterns to .gitignore so it can never be committed.
- Our Astro app is built with: <Flutter / React Native / native Kotlin+Swift / not decided>. Generate the typed client SDK for that; if not decided, generate Dart (Flutter) and TypeScript.

TASK 1 - API (api/)
- Implement every endpoint in openapi/openapi-v1.yaml, updating the spec where the real implementation needs it: health, version, places search, profiles CRUD (max 20 per user), kundali, varga charts, chart images (svg/png, north/south, light/dark), dasha timeline and current dasha, findings/yogas/doshas/ashtakavarga, transits, generic horoscope by Moon sign, personal horoscope, questions + history (including questions about the user's own family profiles and the general health outlook from the Stage 7A decisions), panchang, matching, life events CRUD, prediction feedback + pending check-ins, consent, data export, account deletion, device registration for push, and /v1/admin/* (rules, templates, review queue, learning flag, reports).
- Language from Accept-Language (en, hi; fallback en). Every response includes meta {engine_version, ruleset_version, template_version, model_version, language, generated_at}, and the disclaimer on prediction content.
- Errors in RFC 9457 problem+json with stable code values and localised titles.
- Cursor pagination; ETag and Cache-Control on cacheable responses; gzip/brotli compression.
- Routers stay thin: validation -> service -> repository. No business logic in routers.
- Generate the typed client SDK(s) from the OpenAPI spec into clients/.
- Export a Bruno collection with example requests in en and hi.
- docs/API.md: integration guide for the app team: Firebase sign-in flow, sending the ID token, examples for every endpoint, error codes, caching advice, and the recommended onboarding flow (birth details with time accuracy, then 3-5 past events with training consent).

TASK 2 - AUTH AND ACCESS
- Verify Firebase ID tokens (firebase-admin) on every non-public endpoint; create the internal user on first call; roles (admin, tester) from Firebase custom claims. Add scripts/set_role.py <email-or-uid> <role> to grant roles.
- Users can only access their own profiles, events, questions and feedback: test this on every endpoint.
- The console switches from env-based tester logins to Firebase sign-in with the tester/admin claim (keep the env login only for local development).
- Rate limiting in Redis per user and per IP (generous limits, abuse protection only); request size limits; strict CORS for our web domains (configurable list).

TASK 3 - SECURITY AND PRIVACY
- Encryption keys: AWS KMS envelope encryption in staging/prod, local key fallback for dev (test KMS wiring with a local mock; real KMS comes in Stage 9).
- Never log PII: structlog processors scrub names, birth details, places, notes and tokens; Sentry before_send scrubber.
- Data export (JSON of all the user's data) and deletion (hard delete within 30 days; removed from future training; document backup expiry).
- Consent notices versioned in en and hi; consent changes audit-logged.
- docs/PRIVACY.md: DPDP Act readiness checklist (consent, purpose limitation, export, deletion, grievance contact, breach process), clearly noting that I must confirm final obligations with a lawyer.
- Health-wording and banned-phrases checks also run on API output.
- Review against the OWASP API Security Top 10 and record findings and fixes in docs/SECURITY.md.

TESTS
- Schemathesis contract tests against the running API: no 5xx, responses match the spec.
- Authorization: user A can never read or change user B's data, on every endpoint.
- Firebase token tests with mocked tokens: valid, expired, wrong project, missing, wrong role.
- PII-in-logs test: run a full request set and search the logs for the test birth data (must find nothing).
- Export and delete flows end to end.
- pip-audit and trivy: no high or critical issues.
- If the full Linux run needs more memory, run it in chunks as before, and tell me how much Docker memory to allocate.
- Run on both Mac and the Linux CI-like container.

FINISH: run all tests, update docs/PROGRESS.md, list anything you need me to decide, tell me where the SDK and API docs are for the app team and how they sign in during development, commit as "Stage 8 complete: API v1 and security" and tag stage-8, push to GitHub if the remote is set up, then stop.
