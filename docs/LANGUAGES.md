# Languages: how to add and translate one

The Kundali Engine speaks **English (`en`)** and **Hindi (`hi`)** at launch. Any
other language is added with **files only**. No code changes are needed, and
nothing breaks while a translation is incomplete: every missing text falls back
to English and is logged once in the missing-translations report.

This guide is for translators and for the developer who sets a language up.

## 1. What a language consists of

| File or folder | What it holds |
| --- | --- |
| `content/i18n/languages.yaml` | One line per language: native name, script, direction (ltr/rtl), Noto font, numerals, status |
| `content/i18n/<code>/*.yaml` | Short texts: names of signs, planets, nakshatras, tithis, houses; rule names; reasons; remedies; errors; disclaimer; console labels |
| `content/templates/<code>/*.yaml` | Interpretations: what a yoga, dosha, house lord or planet means, life-area summaries, horoscope openings |
| `content/safety/banned_phrases.yaml` | Words that must never appear in predictions (per language) |
| `content/i18n/glossary_<code>.yaml` | The approved term for each Jyotish concept (Hindi: `glossary_hi.yaml`) |

`<code>` is a BCP-47 code: `ta`, `te`, `bn`, `mr`, `gu`, `kn`, `ml`, `pa`, `or`,
`as`, `ur`, `ne`, `sa`, `ks`, `sd`, `kok`, `mai`, `mni`, `sat`, `doi`, `brx`, or
a regional variant such as `hi-IN`. All 22 scheduled Indian languages already
have a metadata line with status `planned`.

## 2. Set up a new language (developer, 2 minutes)

```bash
uv run python scripts/new_language.py ta
```

This creates `content/i18n/ta/README.yaml`, `content/templates/ta/README.yaml`
and sets `ta` to status `scaffold` in `languages.yaml`. From that moment:

- the API answers `Accept-Language: ta` with `meta.language: "ta"`;
- every text is English until translated;
- each English fallback is logged once and listed by `scripts/i18n_check.py`.

For a language that is not in the list, pass its details:

```bash
uv run python scripts/new_language.py bho --native-name "भोजपुरी" --english-name Bhojpuri \
  --script Deva --font "Noto Sans Devanagari" --numerals deva
```

Statuses: `planned` (not served) → `scaffold` (served, English fallback) →
`beta` (partly translated) → `launched` (complete and reviewed; CI then
fails on any missing key or template). Change the status in
`languages.yaml` by hand when review is done.

## 3. Translate (translator)

### 3.1 Short texts (`content/i18n/<code>/`)

1. Copy a file from `content/i18n/en/` (start with `names.yaml`, then
   `core.yaml`, `rules.yaml`, `matching.yaml`, `console.yaml`) into your
   folder with the same name.
2. Translate the values. **Never change the keys** (the part before `:`).
3. Keep every `{placeholder}` exactly. You may move it within the sentence.
4. Keep ICU forms intact and translate only the words inside them:

   ```yaml
   bav_bindus: "{planet} has {n, plural, one {# bindu} other {# bindus}} ..."
   ```

   Your language's plural categories (`zero`, `one`, `two`, `few`, `many`,
   `other`) come from CLDR. Use the ones your language needs; `other` is
   required.
5. `rules_generated.yaml` is **generated**. Translate the two patterns
   `rule.lordship.pattern` and `rule.placement.pattern` in your `rules.yaml`,
   plus `house.ordinal.*`, `house.lord.*` and `planet.*`, then run
   `uv run python scripts/generate_rule_library.py`.

Arguments with the same value in two forms: where English says
`{house}` ("the 10th lord"), a language may say `{lord}` instead (Hindi
दशमेश). Pairs: `house`/`lord`, `house2`/`lord2`.

Grammar helpers: a language may add `list.sep`, `list.and` and `list.or` to
control how lists are joined (Hindi: `"सूर्य, चंद्र और मंगल"`).

### 3.2 Interpretations (`content/templates/<code>/`)

1. Copy `rules.yaml`, `frames.yaml`, `life_areas.yaml` and `periods.yaml`
   from `content/templates/en/`.
2. Translate every variant. Each entry needs **at least 3 variants** (the
   app picks one per user and day so the text does not repeat).
3. Keep the Jinja variables exactly: `{{ name }}`, `{{ planet }}`,
   `{{ house }}`, `{{ lord }}`, `{{ house_topic }}`, `{{ meaning }}`... They
   arrive already translated from your `content/i18n/<code>/` pack. Do not
   add new variables: CI rejects any variable the engine does not provide.
4. `frames.yaml` holds the strength wording (strong / moderate / weak /
   cancelled) that wraps each rule's meaning. Make the four levels clearly
   different.

### 3.3 Tone (all languages)

- Warm, practical, never fatalistic. A dosha is "a tendency to work with,
  not a fixed outcome".
- **Never** predict death, lifespan or the timing of anyone's death.
- **Health** text never diagnoses. The app adds "please see a doctor" to
  every health summary (`disclaimer.health`).
- Remedies are traditional suggestions and always come with the disclaimer.
- No certainty words ("definitely will", "guaranteed"). Add your language's
  equivalents to `content/safety/banned_phrases.yaml`; CI checks every
  template and every prediction-like string against them.

### 3.4 Script and numbers

- Files are UTF-8. Text is NFC-normalised on load, so either keyboard form is
  fine.
- Right-to-left languages (Urdu, Kashmiri, Sindhi) are marked `rtl` in
  `languages.yaml`; the app and chart images use that flag.
- Digits are Latin by default. `native_numerals` in `languages.yaml` names
  the native digit set (e.g. `deva` → १२३, `arabext` → ۱۲۳) for when native
  digits are switched on.
- Text is shortened only at whole characters (grapheme clusters), so
  conjuncts and vowel signs are never cut in half.

## 4. Check your work

```bash
uv run python scripts/i18n_check.py --lang ta   # every finding for one language
uv run python scripts/i18n_check.py             # all languages (the CI gate)
```

The report lists missing keys, keys that do not exist in English, strings
left in English, placeholders that differ from English, template problems and
banned phrases. For launched languages any of these fails CI; for other
languages only real errors fail (broken syntax, unknown variables, banned
phrases).

Then look at real output in the Test Console (language switch in the
sidebar) or with `Accept-Language: <code>` on `POST /v1/charts/preview`.

## 5. Hindi glossary (summary)

The full list with notes is `content/i18n/glossary_hi.yaml`. Use these forms
everywhere:

| Concept | Hindi |
| --- | --- |
| Lagna / Ascendant | लग्न (Lagna lord: लग्नेश) |
| Sign | राशि (Moon sign: चंद्र राशि) |
| Nakshatra, pada | नक्षत्र, चरण |
| House | भाव, with Sanskrit ordinals: प्रथम … द्वादश |
| House lords | लग्नेश, द्वितीयेश, तृतीयेश, चतुर्थेश, पंचमेश, षष्ठेश, सप्तमेश, अष्टमेश, नवमेश, दशमेश, एकादशेश, द्वादशेश |
| Mahadasha, Antardasha, Pratyantar | महादशा, अंतर्दशा, प्रत्यंतर दशा |
| Yoga, dosha | योग, दोष (cancelled: निरस्त; Neecha Bhanga: नीचभंग) |
| Transit | गोचर |
| Sade Sati, Dhaiya | साढ़े साती, ढैया |
| Aspect, conjunction, sign exchange | दृष्टि, युति, राशि परिवर्तन |
| Exalted, debilitated, own sign, combust, retrograde | उच्च का, नीच का, स्वराशि, अस्त, वक्री |
| Kendra, trikona, dusthana, upachaya | केंद्र, त्रिकोण, दुःस्थान, उपचय |
| Remedy (gemstone, mantra, charity, fast) | उपाय (रत्न, मंत्र, दान, व्रत) |
| Guna Milan, koota, bride, groom | गुण मिलान, कूट, कन्या, वर |

Avoid: मृत्यु/मौत, निश्चित रूप से, अवश्य होगा, लाइलाज/असाध्य, शापित.

## 6. Chart images and fonts

Chart images draw a few labels per language: `planet_abbr.*`, `sign_abbr.*`,
`chart.*` (varga names, markers, legend). Keep them short. The font is the
language's `font` in `languages.yaml`; its glyphs are embedded as a subset
built from these labels. After translating them (or adding a script), add
the Noto font URL to `FONTS` in `scripts/build_font_subsets.py` if needed
and run it; CI fails if a subset misses a character (`--check`).

## 7. Place names

Place search uses GeoNames names in each language (`scripts/build_place_index.py
--langs en,hi,ta`). Where GeoNames is missing or outdated, add a row to
`content/places/display_overrides.tsv` (`geonameid`, language, name,
reason; states as `admin1:IN.21`). Override names are also searchable. Then
rebuild the index.

## 8. For developers

- Code never contains user-facing text. Use `t("key", lang, **args)` from
  `content.i18n` (or `api.i18n`). `scripts/check_hardcoded_text.py` fails CI
  on English prose in code; mark a genuinely non-user-facing line with
  `# i18n: ignore (<reason>)`.
- The rule layer returns messages (`rules.models.Msg`: key + typed
  arguments), never text. `content.messages.render(msg, lang)` turns them
  into text; argument types are listed in that module.
- `content.localize` adds text next to the engine results (rule names,
  interpretations, reasons, timing, life areas, remedies, matching), so stored
  results keep keys for audit and can be re-rendered in any language.
- Every response carries `meta.language` and `meta.template_version`
  (`content/templates/_meta.yaml`; bump it whenever any template changes).
