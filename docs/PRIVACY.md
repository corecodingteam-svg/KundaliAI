# Privacy and DPDP Act readiness

> **This is an engineering checklist, not legal advice.** It records what
> the Kundali Engine does to support India's Digital Personal Data
> Protection Act, 2023 (DPDP Act) and its Rules. **The owner must confirm
> the final obligations with a lawyer** (in particular: whether the Data
> Protection Board's Rules require more, the grievance-officer details, the
> breach-notification timelines, and the wording of both notices).

## What personal data we hold

| Data | Where | Protection |
| --- | --- | --- |
| Account id (random, pseudonymous) | `users.uid` | Never logged. |
| Sign-in email | `users.email` (+ `users.email_index`) | AES-256-GCM field encryption; looked up only through a keyed HMAC-SHA256 hash (`KUNDALI_EMAIL_INDEX_KEY`). Never logged. Shown only to its owner (`GET /v1/me`, export). |
| Password | `users.password_hash` | Only a PBKDF2-HMAC-SHA256 hash (600 000 iterations, random salt); the password itself is never stored or logged. |
| Profile names, birth date and time, birth place name | `birth_profiles` | AES-256-GCM field encryption (column-bound). |
| Birth coordinates, time zone | `birth_profiles.latitude/longitude/tz_name` | Plain columns (needed to compute; not identifying on their own). Never logged (SQL parameter logging is off; `hide_parameters`). |
| Life events (type, date) and notes | `life_events` | Notes encrypted. |
| Questions (text) and answers | `questions` | Text and answer payload encrypted. |
| Predictions, check-ins, comments | `predictions`, `prediction_feedback` | Comments encrypted. |
| Thumbs up/down | `horoscope_reactions` | Engagement only. |
| Push tokens | `devices.token` | Encrypted; a SHA-256 is kept to find re-registrations. |
| Consent and notice acceptance | `users` + `audit_log` | Versions and timestamps; changes audit-logged. |
| Cached charts and personal horoscopes | Redis | Encrypted with the field cipher; keys are hashes; removed on profile edit/deletion, otherwise expire (≤ period end). |
| Participant invite links (accuracy programme) | `participant_invites` | Only the SHA-256 of the link token is stored; the team's note ("who it is for") is encrypted. The token is kept out of request logs (route templates only) and Sentry (path masked). One use; expires (default 14 days); can be withdrawn. |
| Participant submissions (birth details, past events, consent) | `test_profiles` + `birth_profiles` + `life_events` under an internal `console:` user | Encrypted like every console person. Wait for review (`review_status = pending`): excluded from training exports and backtests until a team member approves; rejection deletes everything the person sent. Consent to the privacy notice and training use is recorded with notice versions. |
| Public research cases (Wikidata, CC0) | `data/public/wikidata_cases.jsonl` (git-ignored, local only) | Public figures' birth dates and dated public events, used offline for the accuracy scorecard. Only the Wikidata id, dates, birthplace coordinates and time zone are kept: no names. Never loaded into the app database or used for any user. |
| Training snapshots | `data/training/snapshots/` (S3 in Stage 9) | Pseudonymised (no names, place rounded to district); consented users only; pruned after 30 days. |

Encryption keys: AWS KMS envelope encryption in staging/prod (a KMS-wrapped
data key decrypted in memory at start-up; `scripts/kms_data_key.py`), a
local key only in development. Data stays in AWS Mumbai (ap-south-1).

### Participant page (accuracy programme, Step 2)

People invited by the team enter their own birth details and past events
at `/p/<link>` (English or Hindi). Before sending:

- the page shows the current privacy notice and training-consent text and
  needs both boxes ticked; the **grievance contact in the privacy notice is
  still the placeholder** (`KUNDALI_GRIEVANCE_CONTACT`) and must be set
  before links go to anyone outside the team;
- the page shows no predictions, asks no name (the team's note identifies
  the invite) and loads nothing from outside services;
- until the staging deployment (Stage 9) links work only on the local
  machine or network.

## DPDP readiness checklist

| # | Requirement | Status | How |
| --- | --- | --- | --- |
| 1 | **Notice** before collecting personal data: what, why, how to withdraw, how to complain | ✅ built | `GET /v1/notices` (public): privacy notice `2026-11-v1` in en + hi, with grievance contact and deletion period. The app shows it at sign-up; acceptance stored with `PUT /v1/me/privacy` (version + time, audit-logged). ⚠️ Owner/lawyer to approve the text. |
| 2 | **Consent** free, specific, informed, unambiguous; separate per purpose | ✅ built | Using the app needs only the privacy notice. Using data for model training is a **separate, optional** consent (`PUT /v1/me/consent`, notice `consent.training.v1`), off by default. |
| 3 | **Withdraw consent** as easily as given | ✅ built | Same endpoint with `training_consent: false`; the next and every later training run excludes the user (tested in Stage 7). |
| 4 | **Consent records** | ✅ built | Version + timestamp on the user; every change in `audit_log` (`consent.training`, `notice.privacy`) and in the user's export (`consent_history`). |
| 5 | **Purpose limitation** | ✅ built | Birth data is used to compute the user's own charts, horoscopes and answers. Training uses only consented, pseudonymised records. No advertising, no sale, no sharing. |
| 6 | **Data minimisation** | ✅ built | Only the sign-in email is kept (encrypted; no phone or name); gender optional; notes optional; place rounded to district for training. |
| 7 | **Right to access** (summary of data and processing) | ✅ built | `GET /v1/me/export`: one JSON document with account, decrypted profiles, events, predictions, check-ins, questions, reactions, devices (no tokens), consent and its history. Audit-logged (`data.export`). |
| 8 | **Right to correction** | ✅ built | `PUT /v1/profiles/{id}`, event delete + re-add, consent updates. |
| 9 | **Right to erasure** | ✅ built | `DELETE /v1/me`: hard delete **immediately** (database cascades: profiles, events, questions, predictions, check-ins, reactions, devices; Redis caches dropped). The sign-in email and password hash go with the account row. Profile deletion likewise. |
| 10 | **Erasure from backups and derived data within 30 days** | ✅ built / ⚠️ Stage 9 | Training snapshots older than 30 days are pruned by the nightly export job. RDS backups: 30-day retention (Stage 9 Terraform) so deleted data disappears from backups by `backups_purged_by` (returned by `DELETE /v1/me`). Learned models keep only aggregate weights, never personal rows. |
| 11 | **Grievance redressal** contact | ⚠️ owner | Shown in the privacy notice and `GET /v1/notices` (`grievance_contact`, setting `KUNDALI_GRIEVANCE_CONTACT`). **Placeholder** `grievance@example.invalid` until the owner names the officer and address. |
| 12 | **Reasonable security safeguards** | ✅ built | Field encryption, TLS, signed short-lived access tokens with revocable refresh tokens, hashed passwords, per-user ownership checks, rate limits, no PII in logs or Sentry, audit log. See `docs/SECURITY.md`. |
| 13 | **Breach process** | ⚠️ owner + Stage 9 | Process below; alerting wired in Stage 9 (Sentry, CloudWatch). Lawyer to confirm the notification timelines and the format for the Board and affected users. |
| 14 | **Children's data** (verifiable parental consent for under-18s) | ⚠️ owner decision | The app lets adults save family profiles, including children's birth details, entered by the parent. Whether this needs verifiable parental consent under the DPDP Rules, and whether under-18 users may sign up at all, is for the lawyer. Engineering option: an age gate at sign-up (not built). |
| 15 | **Data localisation / transfer** | ✅ design | Stored in AWS Mumbai. Sign-in is in-house (no outside identity provider). Sub-processors: Sentry (scrubbed errors; choose the EU/US region consciously or self-host), AWS. Optional Claude API (LLM) is **off** by default and, if enabled, receives only engine facts or question text, never names or birth details. Owner to list sub-processors in the notice. |
| 16 | **Retention** | ✅ built | Data kept while the account exists; deleted on request; snapshots 30 days; caches until period end; logs carry no personal data. |
| 17 | **Significant Data Fiduciary** duties (DPIA, audits) | ⚠️ owner | Probably not applicable at launch scale; lawyer to confirm. |

## Breach response process (draft)

1. **Detect:** Sentry/CloudWatch alert, user report, or audit-log anomaly.
2. **Contain** within hours: revoke credentials (KMS key grants, database
   passwords, `KUNDALI_AUTH_SECRET` (rotating it signs everyone out)), block the source, preserve logs.
3. **Assess:** what data, how many users, whether encrypted columns were
   exposed together with the KMS key.
4. **Notify:** the Data Protection Board of India and affected users in the
   form and time the DPDP Rules require (owner + lawyer), in English and
   Hindi; include what happened, what data, what we did, what users can do.
5. **Rotate** the field-encryption data key (`scripts/kms_data_key.py`,
   previous key kept read-only until rows are re-encrypted).
6. **Review** within two weeks; record the root cause and fixes in
   `docs/SECURITY.md`.

## Where this is enforced in code

- Notices and consent: `api/account_services.py`, `content/i18n/*/learning.yaml` (`consent.*`).
- Export and deletion: `api/account_services.py` (`export`, `delete_account`);
  tests: `tests/api/test_v1_db.py::test_export_then_delete_end_to_end`.
- Training exclusion: `learning/pipeline.py`, `learning/config.py`;
  snapshot pruning `prune_snapshots`.
- Encryption: `db/crypto.py`; tests `tests/security/test_keys_guard_console.py`.
- Logs and Sentry: `api/observability.py`; test `tests/security/test_pii_logs.py`.
