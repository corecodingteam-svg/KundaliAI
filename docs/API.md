# Kundali Engine API v1: guide for the app team

**Contract:** [`openapi/openapi-v1.yaml`](../openapi/openapi-v1.yaml) (OpenAPI 3.1,
43 operations). It is generated from the server code by
`scripts/export_openapi.py`, and CI fails if it drifts from the code.

## Mock server (use it now)

```bash
docker compose up -d mock          # http://127.0.0.1:4010
curl -H 'Authorization: Bearer test' http://127.0.0.1:4010/v1/profiles
curl -H 'Authorization: Bearer test' -H 'Prefer: example=hi' \
     'http://127.0.0.1:4010/v1/horoscope/leo?period=daily'
```

- Every operation returns its documented example: English by default, Hindi
  with `Prefer: example=hi`.
- Any non-empty `Authorization: Bearer …` header is accepted. Without one, you
  get `401`.
- The mock validates your requests against the schema (bad input → `422`), so
  it catches contract mistakes early.
- To run the mock without this repo:
  `docker run -p 4010:4010 -v $PWD/openapi:/o stoplight/prism:5.14.1 mock -h 0.0.0.0 /o/openapi-v1.yaml`.

## Conventions

| Topic | Rule |
| --- | --- |
| Base path | `/v1` |
| Success body | `{"data": …, "meta": {engine_version, ruleset_version, template_version, model_version, language, generated_at}}` |
| Errors | RFC 9457 `application/problem+json`: `{type, title, status, code, detail?, instance?, errors?}`. Branch on `code` (stable), show `title` (localised). |
| Language | `Accept-Language` picks any served language (`en`, `hi` at launch; exact tag, then base language, then `en`). `meta.language` says what you got; `meta.template_version` which interpretation templates produced the text. See `docs/LANGUAGES.md`. |
| Auth | `Authorization: Bearer <Firebase ID token>`; only `/v1/health` and `/v1/version` are public. |
| Engine keys | Planets (`sun` … `ketu`), signs `1-12` (Aries = 1), nakshatras `1-27` and dasha lords are language-neutral keys. Responses keep these keys and add text next to them: findings carry `name`, `interpretation`, `timing`, `reason_texts`, `cancellation_texts`, `life_areas[].text`, remedy `text`; matching carries `text` (koota names and explanations, verdict, flags, Manglik). Reasons also stay as `{key, args}` messages for audit. |
| Dates | ISO 8601. Datetimes are UTC (`Z`) unless the field is local, e.g. panchang times carry their offset. |
| Regions | `PlaceResult.region` (e.g. `IN.36`) from place search should be sent back as `birth.place.region`; it selects the Purnimanta/Amanta month. Both month names are always returned. |
| Durations | `utc_offset` in charts is an ISO 8601 duration (`PT5H30M`); in requests, send `"+05:30"`. |
| Pagination | `?cursor=&limit=`; the response has `data.next_cursor` (null on the last page). |
| Status | `x-status: live` operations work on the real server today. `x-status: draft` operations return `501 not_implemented` until their stage lands. |

## Live today (real server, `docker compose up api`)

| Endpoint | Notes |
| --- | --- |
| `GET /v1/health`, `GET /v1/version` | public |
| `GET /v1/places/search?q=&lang=&limit=` | English or Hindi query and display; old names (Bombay) work; `"Lucknow, Uttar"` narrows by state |
| `POST /v1/charts/preview` | **Internal (tester role)**, not for the app. D1 + 16 vargas + current Vimshottari/Yogini dasha + panchang at birth + transits (Sade Sati/Dhaiya) at `at` + Ashtakavarga; nothing is stored. In local dev, send `X-Dev-Role: tester`. |
| `POST /v1/matching/preview` | **Internal (tester role).** Guna Milan (8 kootas, explanation keys) + Manglik for two births; nothing is stored. |
| `GET /v1/horoscope/{moon_sign}?period=&date=` | **Public.** Generic horoscope (Moon sign as Lagna, transits only), pre-generated nightly and served from the cache; `Cache-Control: public, max-age=` until the period ends. Text in the `Accept-Language` language. |
| `GET /v1/horoscope/{moon_sign}/preview` | **Internal (tester role).** Same, computed fresh. |
| `POST /v1/horoscope/preview` | **Internal (tester role).** Personal horoscope for unsaved birth details (dasha, transits from Moon and Lagna, Ashtakavarga, active yogas; yearly = Varshphal year). |
| `POST /v1/charts/preview/image` | **Internal (tester role).** Production chart image: North/South Indian, any varga, light/dark, degrees, SVG or PNG (1x/2x/3x; 503 `png_unavailable` without Cairo). Version headers `X-Engine-Version` etc. |

Horoscope fields: `overall_score`, `areas[]` (score, band, text, `drivers`),
`summary`, `key_dates[]`, `events[]`, `lucky` (colour, number, hora window,
rule), `dos`, `donts`, `remedies` + `remedies_disclaimer`, `predictions[]`
(`prediction_id`, area, kind, window, `rule_ids`), `dasha`, `varshphal`,
`versions` (incl. `scoring_version`) and `disclaimer`. Rules: ADR 0007.
`GET /v1/profiles/{id}/horoscope` and `/charts/{varga}/image` use the same
builders once profiles are stored (Stage 8).

## Questions or changes

Propose contract changes before building against a new shape. Draft
operations may still change until their stage is done; live ones change only
with a version bump.
