# Security

Stage 8 security design and the review against the **OWASP API Security
Top 10 (2023)**. Privacy (DPDP Act) is in `docs/PRIVACY.md`; deployment
hardening (TLS, WAF, network, backups, alerting) lands in Stage 9.

## Design summary

| Layer | Control | Code |
| --- | --- | --- |
| Authentication | Own email + password accounts. Access tokens (HS256, 15 min, `KUNDALI_AUTH_SECRET`) verified on every non-public request (signature, expiry, issuer, token type, 10 s clock skew); refresh tokens (30 days) carry the account's token version, so sign-out and password changes revoke them. Passwords: PBKDF2-HMAC-SHA256, 600 000 iterations; login always does one full hash (no account-existence timing leak) and answers the same `invalid_credentials` for unknown emails and wrong passwords; per-email attempt limit on top of the per-IP limit. Emails encrypted, found by HMAC index. Missing keys outside dev: 503, never "allow". | `api/accounts.py`, `api/auth.py`, `api/auth_services.py` |
| Dev shortcuts | `X-Dev-User` / `X-Dev-Role` / `X-Console-Token` only when `KUNDALI_ENV=dev`; ignored in staging and prod. Emulator tokens refused outside dev. | `api/auth.py` |
| Roles | Custom claim `role` (`tester`, `admin`) set by `scripts/set_role.py`; plain users otherwise. Tester endpoints exist only in dev/staging (404 in prod); admin endpoints need the admin claim everywhere. | `api/auth.py`, `api/deps.py` |
| Object access | Every id is resolved through the caller (`owned_profile`, `_owned_prediction`, device/user scoping); foreign ids answer 404. | `api/user_services.py`, `api/account_services.py` |
| Input | Pydantic models with `extra="forbid"`, ranges and patterns; dates limited to the ephemeris range (1800-2399); bodies ≤ 64 KB; malformed JSON → 400. | `api/schemas/*`, `api/middleware.py` |
| Abuse | Redis rate limits per IP (600/min), per user (300/min) and for heavy operations (30/min: questions, matching, PNG); 429 + `Retry-After`. | `api/ratelimit.py` |
| Transport | Strict CORS allow-list (`KUNDALI_CORS_ORIGINS`), HSTS in staging/prod, `nosniff`, `X-Frame-Options: DENY`, CSP `default-src 'none'`, `Cache-Control: no-store` by default. TLS terminates at the load balancer (Stage 9). | `api/middleware.py` |
| Data at rest | AES-256-GCM field encryption, AWS KMS envelope keys in staging/prod, key rotation by key id. | `db/crypto.py` |
| Logs | JSON logs; route templates only; scrubbers for keys and patterns; third-party log arguments dropped; exception messages dropped (types and frames only); SQL parameters hidden; Sentry `before_send` scrubber. | `api/observability.py` |
| Output | Banned-phrase / health-wording guard on every prediction response. | `api/output_guard.py` |
| Secrets | Service-account JSON and keys only via environment variables; `.gitignore` blocks credential files (tested). | `.gitignore`, `tests/security/test_keys_guard_console.py` |
| Audit | Consent, privacy notice, export, deletion, rule edits, role grants and event verification are audit-logged with the internal user id only. | `db/repositories.py` (`AuditRepo`) |

## OWASP API Security Top 10 (2023) review

| Risk | Assessment | Evidence / fixes |
| --- | --- | --- |
| **API1 Broken Object Level Authorization** | Addressed | All profile, event, question, prediction, device and reaction ids are looked up together with the caller's user id; foreign ids answer 404 (no existence leak). `test_user_b_can_never_read_or_change_user_a_data` walks **every** user route with an id in its path (discovered from the app, so new routes are covered automatically) plus list, export, matching and reaction bodies. |
| **API2 Broken Authentication** | Addressed | Tokens signed and checked with PyJWT (HS256 only; the algorithm is never taken from the token). Tests: valid, expired, future-issued, wrong issuer, forged signature, refresh token used as access token, dev-key token refused in staging, malformed headers, missing token, missing keys (503); sign-up/sign-in/refresh/sign-out/password change against PostgreSQL. Account uids (`u_` prefix) can never be internal users (`console:`, `import:`, `dev:`); a deleted account's still-valid token is refused rather than re-creating the user; the console token and dev headers work only with `KUNDALI_ENV=dev`. No password reset by email yet (operator reset with `scripts/set_role.py --password`). |
| **API3 Broken Object Property Level Authorization** | Addressed | Request models forbid unknown fields, so users cannot set `verified`, `source`, `role`, `user_id` or timestamps (mass assignment). Responses use explicit output models: device tokens are never returned; question history omits internal `working`; export decrypts only the caller's data. |
| **API4 Unrestricted Resource Consumption** | Addressed | Rate limits (IP, user, heavy); 64 KB body limit; `limit` caps on every list (≤ 100; dasha ≤ 500); question ranges ≤ 180 months; dasha levels ≤ 5; dates restricted to 1800-2399. **Fixed during review:** a far-future date (year 7853) made panchang compute for seconds and then fail with 500 (found by Schemathesis): all date inputs are now range-checked (422 `date_out_of_range`). Place search now needs sign-in. |
| **API5 Broken Function Level Authorization** | Addressed | Role checks in one dependency (`require_role`); tester endpoints hidden (404) in prod; admin endpoints need the admin claim. Tested for user/tester/admin/unknown-role claims in staging and prod settings. |
| **API6 Unrestricted Access to Sensitive Business Flows** | Addressed | No payments or account-value flows. Questions and matching are compute-heavy and have a tighter limit. Account deletion needs a valid token for that account. |
| **API7 Server-Side Request Forgery** | Not applicable | The API never fetches user-supplied URLs. Outbound calls go only to fixed hosts (Google key endpoint, KMS, optional Claude API, Sentry). |
| **API8 Security Misconfiguration** | Addressed / Stage 9 | Security headers, strict CORS, problem responses that never echo internals, `/v1/docs` only serves the spec. **Fixed during review:** uvicorn's access log (raw paths + query strings with coordinates) is disabled and replaced by a scrubbed request log; library log arguments and exception messages (a Postgres `DETAIL` echoed key values) no longer reach logs; SQLAlchemy statement/parameter logging forced off. Stage 9: TLS, WAF, private subnets, least-privilege IAM, secret rotation. |
| **API9 Improper Inventory Management** | Addressed | One versioned contract (`openapi/openapi-v1.yaml`, CI drift test); all 78 operations live, none hidden; internal operations marked `x-internal` and excluded from the SDK and Bruno; console deployed to staging only. |
| **API10 Unsafe Consumption of APIs** | Addressed | No outside identity provider; KMS responses checked (32-byte key, encryption context); the optional LLM may only classify topics or rephrase engine facts and is fact-checked (Stages 6/7A); its output never sets timings. |

## Other findings fixed in Stage 8

| Finding | Found by | Fix |
| --- | --- | --- |
| First requests of a new user in parallel → 500 (unique-key race creating the user) | Schemathesis (4 workers) | Atomic `INSERT … ON CONFLICT DO NOTHING` in `UserRepo.get_or_create`. |
| Malformed JSON bodies answered 400, not documented | Schemathesis | 400 `bad_request` documented on every operation with a body. |
| Naive local times/offsets did not match RFC 3339 formats in the spec | Schemathesis | Spec uses `partial-time` and patterns for local times and signed offsets. |
| `404` for foreign profile ids in request bodies undocumented | Schemathesis | Documented for matching and reactions. |

## Participant page (accuracy programme, Step 2)

`/p/<token>` is the only page served without sign-in that accepts personal
data. Controls:

- **Token**: 32 random URL-safe characters (`secrets.token_urlsafe(24)`),
  stored as SHA-256 only; one submission; expires (1–60 days, default 14);
  withdrawable. Unknown, used, expired and withdrawn links all answer the
  same 404 page.
- **No token leaks**: request logs carry the route template, never the path;
  Sentry URLs are masked (`/p/{token}`); `Referrer-Policy: no-referrer`.
- **Page**: server-rendered (Jinja2, autoescaped), no JavaScript, no outside
  resources; `Content-Security-Policy: default-src 'none'; style-src
  'nonce-…'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`;
  `Cache-Control: no-store`; `noindex`.
- **Abuse**: per-IP rate limit (Redis), 20 KB body limit, every field
  validated server-side; the final step locks the invite row
  (`SELECT … FOR UPDATE`) so a double submit cannot save twice.
- **Review**: submissions never reach training or backtests until a team
  member approves them (`review_status`).

## Dependency and container scans

Run before each release (CI from Stage 9):

```bash
uv export --frozen --all-extras --all-groups --no-hashes --no-emit-project \
  --format requirements-txt > /tmp/req.txt && uv run pip-audit -r /tmp/req.txt --no-deps
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:0.57.1 \
  image --severity HIGH,CRITICAL --ignore-unfixed kundali-api:dev
```

Results for Stage 8 are recorded in `docs/PROGRESS.md` (Stage 8 section).

## Reporting a vulnerability

Email the owner (address in the private runbook). Do not open public issues.
