# ADR 0006: Content, templates and the language framework

Status: accepted (Stage 5, 2026-11-10). Owner review pending on the items in
"Open questions".

## Context

CLAUDE.md Part 5, Step 9: interpretation templates per rule, life area and
period in `en` and `hi`; any language addable with files only; never crash on
missing translations; script-safe text; no hard-coded user-facing text.

## Decisions

1. **Packs are folders of YAML per language** (`content/i18n/<code>/*.yaml`,
   merged), with dotted keys. Metadata (script, direction, font, numerals,
   status) lives in `content/i18n/languages.yaml`, pre-filled for all 22
   scheduled languages plus Nepali.
2. **Fallback chain** exact tag → base language → English. A miss is logged
   once per (language, key) and recorded in an in-memory report
   (`catalog().missing`, writable to JSON). Lookups never raise; a broken ICU
   pattern returns the raw pattern; an unreadable pack file is skipped.
3. **ICU MessageFormat via Babel.** Babel has CLDR plural rules, numbers,
   dates and lists but no MessageFormat parser, so `content/icu.py` adds a
   small one (simple arguments, `plural`, `selectordinal`, `select`,
   `number`, ICU quoting). No new dependency.
4. **Rules return messages, not English.** `rules.models.Msg` (key + typed
   arguments: planet keys, sign and house numbers, references, nested
   messages) replaces the plain-English reason strings of Stage 4.
   `content.messages.render` localises them. Argument types are encoded in
   the argument name so translators only see `{planet}`, `{house}`.
   Equivalent forms are allowed: `{house}` ("10th") or `{lord}` (दशमेश).
5. **Templates are Jinja2 strings inside YAML** (`content/templates/<code>/`),
   rendered in Jinja's immutable sandbox with `StrictUndefined`, filled only
   with engine facts that are already localised. The variables each template
   kind may use are fixed (`content.templates.ALLOWED_VARS`) and checked
   statically in CI.
6. **Composition for strength-aware text.** A rule's text = its *meaning*
   (3+ variants, specific to the rule or rule group) wrapped in a *frame*
   (3+ variants per strength level: strong / moderate / weak / cancelled, per
   group: supportive yoga, challenge, mixed, house lord, planet in house). A
   rule may override a level with its own full text (done for cancelled
   Manglik). Lordship (144) and placement (108) rules use group meanings
   built from translated house topics and planet significations, with an
   own-house wording for a lord in its own house.
7. **Template lookup**: rule id, then the longest group prefix
   (`dhana_yoga.lords_2_11` → `dhana_yoga`), with `alias` for shared
   meanings (Mahapurusha from the Moon reuses the Lagna version).
8. **Deterministic variants**: `sha256(seed | date | kind | key | part |
   rule)`, seed = user id or Moon sign. Same input, date and versions →
   identical text; different days differ.
9. **Strength bands**: strong ≥ 0.66, moderate ≥ 0.40, else weak. Score
   bands for life areas and periods: low < 40, mixed < 60, good < 75, strong.
10. **Safety**: banned phrases per language (`content/safety/`), whole-word
    for Latin script, substring otherwise, with an allow-list (महामृत्युंजय).
    Every health summary appends `disclaimer.health` (see a doctor). Remedies
    carry `disclaimer.remedies` and the guidance disclaimer.
11. **Hindi style**: Sanskrit house ordinals (प्रथम … द्वादश) and named lords
    (लग्नेश … द्वादशेश), which do not inflect; glossary in
    `content/i18n/glossary_hi.yaml`. Hindi list joiner "क, ख और ग" (pack
    keys `list.*`) instead of CLDR's "क, ख, और ग".
12. **Numerals**: Latin digits by default in every language; native digits
    available per language (`native_numerals`), not switched on at launch.
13. **API**: `Accept-Language` selects any *served* language (status not
    `planned` and a pack exists); `meta.template_version` comes from
    `content/templates/_meta.yaml` (1.0.0) unless pinned by
    `KUNDALI_TEMPLATE_VERSION`. Localised fields are added next to the keys
    (`LocalizedFindings`, `MatchingOut.text`), so stored results stay
    auditable and re-renderable.
14. **Hard-coded text gate**: `scripts/check_hardcoded_text.py` (AST scan of
    api, rules, content, console, horoscope, render, engine) fails CI on
    English prose outside docstrings, errors, logs and API documentation.
    Exceptions need `# i18n: ignore (<reason>)`. Current exceptions: golden
    diff item ids in `tools/console/accuracy.py` (they match reference CSV
    fields), a font name, the default test place, OpenAPI descriptions.
15. **Place names**: `content/places/display_overrides.tsv` now accepts
    state overrides (`admin1:IN.21`) and makes override names searchable.

## Open questions for the owner

- Native digits for Hindi (१२३) in the app: off at launch. Switch on?
- Aurangabad → Chhatrapati Sambhajinagar and Port Blair → Sri Vijaya Puram
  (official renames GeoNames has not adopted).
- Hindi register: Sanskritised Jyotish terms (भाव, लग्नेश) with everyday
  Hindi sentences. Confirm with the native-speaker review.

## Consequences

- Stage 4 review text changed slightly ("Lagna (house 8) and Venus (house
  12)" instead of "lagna (house 8), venus (house 12)").
- The OpenAPI examples carry bilingual findings; examples keep every yoga
  and dosha but only 3 lordship and 3 placement rules to keep the spec under
  1 MB.
