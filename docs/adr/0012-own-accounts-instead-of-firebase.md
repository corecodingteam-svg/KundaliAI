# ADR 0012: Own email + password accounts instead of Firebase

- Status: accepted (owner decision, 2026-11-30)
- Supersedes: ADR 0010 decisions 1, 2, 3 and 5. Decision 6 gains a switch (below).

## Context

The owner removed Firebase from the project: no outside identity provider, no Google service
account, no Firebase SDK in the app. The API runs self-hosted (kundlipro.advaitamaa.com).

## Decisions

1. **The API owns sign-in.** `POST /v1/auth/register | login | refresh | logout | password`.
   Email (normalised to lower case) + password (at least 10 characters).
2. **Tokens:** HS256 JWTs signed with `KUNDALI_AUTH_SECRET` (PyJWT, algorithm fixed by the
   server). Access token 15 minutes (uid + role). Refresh token 30 days (uid + the account's
   `token_version`); sign-out and password changes bump the version, revoking every refresh
   token. No server-side session table.
3. **Passwords:** PBKDF2-HMAC-SHA256, 600 000 iterations, 16-byte salt (standard library);
   re-hashed on login when the iteration count rises. Login always performs one full hash and
   answers the same `invalid_credentials` for unknown emails and wrong passwords. Per-email
   attempt limit (the heavy bucket) on top of the per-IP limit.
4. **Emails are personal data:** stored encrypted (`EncryptedText("users.email")`) and found
   through `email_index` = HMAC-SHA256(`KUNDALI_EMAIL_INDEX_KEY`, email). The key must never be
   rotated casually (accounts become unfindable).
5. **Roles are stored on the account** (`users.roles`: user, tester, admin), set with
   `scripts/set_role.py` (which can also create accounts and reset passwords). The access token
   carries a copy, so a change applies at the next refresh (at most 15 minutes).
6. **Accounts are created only by sign-up** (or the script). A token for a deleted account is
   refused; it never re-creates the user. `users.firebase_uid` became `users.uid` (migration
   b2c3d4e5f6a7); old Firebase ids stay but can no longer sign in.
7. **Console:** signs testers in with the same accounts (`tools/console/account_auth.py`).
   Tester endpoints stay internal (dev/staging); `KUNDALI_INTERNAL_ENDPOINTS_IN_PROD=true`
   serves them in production for a self-hosted console, still behind the tester/admin role.
8. **Keys:** both keys are required outside dev/test; without them every authenticated call
   answers 503 `auth_unavailable` (never "allow"). Dev/test use built-in dev keys.

## Not built (yet)

Password reset by email (no mail service; operator reset with `set_role.py --password`), email
verification, sign-in with Google/phone, per-device session list.
