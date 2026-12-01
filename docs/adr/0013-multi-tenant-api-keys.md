# ADR 0013: Multi-tenant API keys

Date: 2026-12-01 · Status: accepted (owner request)

## Context

The engine was built for one app. The owner now wants other applications (first: the GrahVarta
backend, to show a client's full kundli to an astrologer during a chat) to use it, each with its
own data kept apart.

## Decision

* A **tenant** is a client application with its own API key (`tenants` table). Only the SHA-256
  of the key is stored; `scripts/tenant.py` creates, lists, rotates, disables and enables tenants
  and records each change in the audit log.
* Tenants call server-to-server with `X-Client-Id: kp_<prefix>` and `X-Client-Secret: <secret>`
  (update 2026-12-01, owner request: replaced the single `X-Api-Key` header, which is no longer
  read) and may act for one of their users with `X-Tenant-User: <their user id>` (default `service`). The caller's uid becomes
  `tenant:<slug>:<user>`, and the user row carries `tenant_id`. So stored profiles, charts,
  predictions and feedback of one tenant are never visible to another tenant or to own-app
  accounts. Existing endpoints work unchanged for tenant users.
* A tenant key carries the `user` role (or `tester` if set); it never grants `admin`.
* Each tenant has a per-minute rate limit (`rate_limit_per_minute`, default 600) on top of the
  per-user limits. Keys are looked up through a 30-second cache, so a rotated or disabled key
  stops working within 30 seconds.
* `X-Client-Id` / `X-Client-Secret` are deliberately **not** in the CORS allow-list: they are
  server secrets and must never be shipped in a browser or mobile app.
* New stateless endpoints for tenants: `GET /v1/tenant/me`, `POST /v1/tenant/kundli` (chart,
  vargas, dashas, panchang at birth, transits, Ashtakavarga, findings and the birth report in one
  call; nothing stored) and `POST /v1/tenant/kundli/image`.

## Setup

```bash
uv run alembic upgrade head
uv run python scripts/tenant.py create grahvarta "GrahVarta"   # key printed once
```

Give the Client ID and Client Secret to the tenant as secrets (GrahVarta: `KUNDLI_PRO_CLIENT_ID` and
`KUNDLI_PRO_CLIENT_SECRET` in `backend/.env`).

## Update 2026-12-01: managed from the console

Admins manage tenants in the console's **Tenants** page (shown only to the `admin` role) through
`/v1/admin/tenants`: register (returns the Client ID and Client Secret once), list (Client ID, state,
rate limit, user count; never secrets), enable/disable API access, change name, role (`user` or
`tester`, never `admin`) and rate limit, and rotate the credentials. Internally a Client ID + Secret
pair is the old key format `kp_<prefix>_<secret>`, so existing tenants kept working without a
migration; the Client ID is the stored `key_prefix`. Changes are audit-logged with the admin's uid
and reach every API process within the 30-second cache.

## Update 2026-12-01: usage analytics

Every call made with a tenant's credentials (including ones refused by its rate limit) is counted
in `tenant_usage` (migration `d4e5f6a7b8c9`) per India-time hour, method, route template and status
code, with the total and slowest duration (`api/tenant_usage.py`). Counts are buffered in memory
and upserted at most every 10 seconds off the event loop, so calls never wait on the database;
a crash loses at most those seconds. No tenant user ids, paths or bodies are stored. Admins see it
in the console's Tenants > API usage tab (`GET /v1/admin/tenants/usage`,
`GET /v1/admin/tenants/{slug}/usage`, `days` = 1-366). Rows are small (one per tenant, hour, route
and status); no retention job yet.
