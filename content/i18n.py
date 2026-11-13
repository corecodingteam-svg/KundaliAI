"""Translation layer: YAML packs per language, ICU messages, fallback, metadata.

Packs live in ``content/i18n/<code>/*.yaml`` (all files of a language are
merged; keys are dotted paths). ``languages.yaml`` holds per-language
metadata (script, direction, font, numerals, status).

Lookup order for a key: exact tag (``hi-IN``) → base language (``hi``) →
English. A key missing in the requested language returns the English text,
is logged once per (language, key) and recorded in the missing-translations
report. Nothing here ever raises on missing or broken translations
(CLAUDE.md Part 3, rule 6).

Adding a language needs files only: see ``docs/LANGUAGES.md`` and
``scripts/new_language.py``.
"""

from __future__ import annotations

import json
import logging
import threading
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any, Literal

import yaml
from babel.dates import format_date as _babel_date
from babel.lists import format_list as _babel_list

from content.icu import babel_locale, format_message
from content.text import nfc, to_digits

I18N_DIR = Path(__file__).resolve().parent / "i18n"
DEFAULT_LANGUAGE = "en"

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------- metadata


@dataclass(frozen=True)
class LanguageInfo:
    """Metadata for one language (``content/i18n/languages.yaml``)."""

    code: str
    native_name: str
    english_name: str
    script: str
    direction: Literal["ltr", "rtl"]
    font: str
    numerals: str
    native_numerals: str
    babel: str
    status: str

    @property
    def rtl(self) -> bool:
        return self.direction == "rtl"


def _flatten(node: Any, prefix: str, out: dict[str, str], source: str) -> None:
    if isinstance(node, Mapping):
        for k, v in node.items():
            _flatten(v, f"{prefix}.{k}" if prefix else str(k), out, source)
    elif node is None:
        return
    elif isinstance(node, list):
        logger.warning("i18n %s: list value at %s ignored (use templates)", source, prefix)
    else:
        if prefix in out:
            logger.warning("i18n %s: duplicate key %s", source, prefix)
        out[prefix] = nfc(str(node))


class MissingTranslations:
    """Thread-safe record of keys that fell back to English."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._seen: dict[str, set[str]] = {}

    def record(self, lang: str, key: str) -> bool:
        """Record a miss; True the first time this (lang, key) is seen."""
        with self._lock:
            keys = self._seen.setdefault(lang, set())
            if key in keys:
                return False
            keys.add(key)
            return True

    def report(self) -> dict[str, list[str]]:
        with self._lock:
            return {lang: sorted(keys) for lang, keys in sorted(self._seen.items())}

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.report(), ensure_ascii=False, indent=2), encoding="utf-8")

    def clear(self) -> None:
        with self._lock:
            self._seen.clear()


class Catalog:
    """All packs and language metadata under one directory."""

    def __init__(self, root: Path = I18N_DIR) -> None:
        self.root = root
        self._packs: dict[str, dict[str, str]] = {}
        self._lock = threading.Lock()
        self.unreadable: list[str] = []  # "lang/file.yaml" packs that failed to parse
        self.missing = MissingTranslations()
        self._meta = self._load_meta()

    # -- loading ---------------------------------------------------------------

    def _load_meta(self) -> dict[str, LanguageInfo]:
        path = self.root / "languages.yaml"
        raw: dict[str, Any] = {}
        if path.is_file():
            try:
                raw = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get(
                    "languages", {}
                ) or {}
            except yaml.YAMLError as exc:
                logger.error("languages.yaml unreadable: %s", exc)
        out: dict[str, LanguageInfo] = {}
        for code, m in raw.items():
            try:
                out[str(code)] = LanguageInfo(
                    code=str(code),
                    native_name=str(m.get("native_name", code)),
                    english_name=str(m.get("english_name", code)),
                    script=str(m.get("script", "Latn")),
                    direction="rtl" if m.get("direction") == "rtl" else "ltr",
                    font=str(m.get("font", "Noto Sans")),  # i18n: ignore (font family name)
                    numerals=str(m.get("numerals", "latn")),
                    native_numerals=str(m.get("native_numerals", m.get("numerals", "latn"))),
                    babel=str(m.get("babel", code)),
                    status=str(m.get("status", "scaffold")),
                )
            except AttributeError:
                logger.error("languages.yaml: entry %s is not a mapping", code)
        return out

    def pack(self, lang: str) -> dict[str, str]:
        """Flattened pack for exactly ``lang`` (empty if none)."""
        with self._lock:
            cached = self._packs.get(lang)
            if cached is not None:
                return cached
            out: dict[str, str] = {}
            folder = self.root / lang
            files = sorted(folder.glob("*.yaml")) if folder.is_dir() else []
            for f in files:
                try:
                    data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
                except (yaml.YAMLError, UnicodeDecodeError) as exc:
                    logger.error("i18n pack %s unreadable, skipped: %s", f.name, exc)
                    self.unreadable.append(f"{lang}/{f.name}")
                    continue
                if isinstance(data, Mapping):
                    _flatten(data, "", out, f"{lang}/{f.name}")
            self._packs[lang] = out
            return out

    def reload(self) -> None:
        with self._lock:
            self._packs.clear()
        self._meta = self._load_meta()

    # -- languages -------------------------------------------------------------

    def languages(self) -> dict[str, LanguageInfo]:
        return dict(self._meta)

    def info(self, lang: str) -> LanguageInfo:
        """Metadata for a tag (exact, then base language, then a neutral default)."""
        for code in (lang, lang.split("-")[0]):
            if code in self._meta:
                return self._meta[code]
        return LanguageInfo(
            lang, lang, lang, "Latn", "ltr", "Noto Sans", "latn", "latn", lang, "scaffold"
        )  # i18n: ignore (font family name)

    def has_pack(self, lang: str) -> bool:
        return (self.root / lang).is_dir()

    def served(self) -> list[str]:
        """Languages the API answers in: every non-planned entry with a pack."""
        out = [c for c, m in self._meta.items() if m.status != "planned" and self.has_pack(c)]
        return out or [DEFAULT_LANGUAGE]

    @staticmethod
    def chain(lang: str) -> list[str]:
        """Fallback chain: exact → base language → English."""
        out: list[str] = []
        for code in (lang, lang.split("-")[0], DEFAULT_LANGUAGE):
            if code and code not in out:
                out.append(code)
        return out

    # -- lookup ----------------------------------------------------------------

    def has(self, key: str, lang: str) -> bool:
        """True if ``key`` exists in ``lang`` itself (no fallback)."""
        return key in self.pack(lang)

    def raw(self, key: str, lang: str) -> str | None:
        """Pattern for ``key`` via the fallback chain; records misses."""
        for code in self.chain(lang):
            value = self.pack(code).get(key)
            if value is not None:
                if lang not in (code, DEFAULT_LANGUAGE):
                    self._miss(lang, key)
                return value
        self._miss(DEFAULT_LANGUAGE if lang == DEFAULT_LANGUAGE else lang, key)
        return None

    def _miss(self, lang: str, key: str) -> None:
        if self.missing.record(lang, key):
            logger.warning("missing translation key=%s lang=%s", key, lang)

    def t(self, key: str, lang: str = DEFAULT_LANGUAGE, /, **args: Any) -> str:
        """Translate and format ``key``. Missing everywhere → the key itself."""
        pattern = self.raw(key, lang)
        if pattern is None:
            return key
        text = (
            format_message(pattern, args, self.info(lang).babel)
            if args or "{" in pattern
            else pattern
        )
        return nfc(text)


_DEFAULT: Catalog | None = None
_DEFAULT_LOCK = threading.Lock()


def catalog() -> Catalog:
    """The process-wide catalog for ``content/i18n``."""
    global _DEFAULT  # noqa: PLW0603
    with _DEFAULT_LOCK:
        if _DEFAULT is None:
            _DEFAULT = Catalog()
        return _DEFAULT


def t(key: str, lang: str = DEFAULT_LANGUAGE, /, **args: Any) -> str:
    """Translate ``key`` into ``lang`` (English fallback, never raises)."""
    return catalog().t(key, lang, **args)


# ---------------------------------------------------------------- negotiation


def negotiate_language(accept_language: str | None, served: Iterable[str] | None = None) -> str:
    """Best served language for an Accept-Language header (exact tag, then
    base language; English when nothing matches)."""
    available = list(served) if served is not None else catalog().served()
    if not accept_language:
        return DEFAULT_LANGUAGE
    choices: list[tuple[float, int, str]] = []
    for i, item in enumerate(accept_language.split(",")):
        parts = item.strip().split(";")
        tag = parts[0].strip()
        q = 1.0
        for param in parts[1:]:
            name, _, val = param.strip().partition("=")
            if name == "q":
                try:
                    q = float(val)
                except ValueError:
                    q = 0.0
        if q <= 0 or not tag:
            continue
        lower = {c.lower(): c for c in available}
        match = lower.get(tag.lower()) or lower.get(tag.split("-")[0].lower())
        if match:
            choices.append((-q, i, match))
    return min(choices)[2] if choices else DEFAULT_LANGUAGE


# ---------------------------------------------------------------- formatting


def digits(text: str, lang: str, native: bool | None = None) -> str:
    """Apply the language's numeral setting (or native digits when asked)."""
    info = catalog().info(lang)
    system = info.native_numerals if native else info.numerals
    return to_digits(text, system)


def format_number(value: float | int, lang: str, native: bool | None = None) -> str:
    """Locale number (grouping, decimal sign) in the configured digits."""
    return digits(
        format_message("{v, number}", {"v": value}, catalog().info(lang).babel), lang, native
    )


def format_date(
    value: date | datetime, lang: str, fmt: str = "long", native: bool | None = None
) -> str:
    """Locale date (Babel/CLDR), e.g. '15 August 1990' / '15 अगस्त 1990'."""
    d = value.date() if isinstance(value, datetime) else value
    try:
        text = _babel_date(d, format=fmt, locale=babel_locale(catalog().info(lang).babel))
    except (ValueError, KeyError) as exc:
        logger.warning("date format failed for %s: %s", lang, exc)
        text = d.isoformat()
    return digits(nfc(text), lang, native)


def format_list(items: Iterable[str], lang: str, style: Literal["and", "or"] = "and") -> str:
    """Locale list: 'A, B and C' / 'A, B और C'; 'or' lists likewise."""
    seq = [s for s in items if s]
    if not seq:
        return ""
    # A pack may define its own joiners (list.sep, list.and, list.or), e.g. Hindi
    # "क, ख और ग" where CLDR has "क, ख, और ग".
    cat = catalog()
    last = next(
        (
            cat.pack(c).get(f"list.{style}")
            for c in cat.chain(lang)
            if c != DEFAULT_LANGUAGE and cat.pack(c).get(f"list.{style}")
        ),
        None,
    )
    if last is not None:
        sep = next(
            (cat.pack(c)["list.sep"] for c in cat.chain(lang) if "list.sep" in cat.pack(c)), ", "
        )
        return nfc(seq[0] if len(seq) == 1 else sep.join(seq[:-1]) + last + seq[-1])
    babel_style: Literal["standard", "or"] = "standard" if style == "and" else "or"
    try:
        return nfc(
            _babel_list(seq, style=babel_style, locale=babel_locale(catalog().info(lang).babel))
        )
    except (ValueError, KeyError):
        return ", ".join(seq)


# ---------------------------------------------------------------- names

SIGN_KEYS = (
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
)  # fmt: skip
NAKSHATRA_KEYS = (
    "ashwini", "bharani", "krittika", "rohini", "mrigashira", "ardra", "punarvasu",
    "pushya", "ashlesha", "magha", "purva_phalguni", "uttara_phalguni", "hasta",
    "chitra", "swati", "vishakha", "anuradha", "jyeshtha", "mula", "purva_ashadha",
    "uttara_ashadha", "shravana", "dhanishta", "shatabhisha", "purva_bhadrapada",
    "uttara_bhadrapada", "revati",
)  # fmt: skip
WEEKDAY_KEYS = ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday")


def planet(key: str, lang: str) -> str:
    return t(f"planet.{key}", lang)


def sign(number: int, lang: str) -> str:
    return t(f"sign.{SIGN_KEYS[(number - 1) % 12]}", lang)


def nakshatra(number: int, lang: str) -> str:
    return t(f"nakshatra.{NAKSHATRA_KEYS[(number - 1) % 27]}", lang)


def house(number: int, lang: str) -> str:
    """Ordinal house label: '10th' / 'दशम'."""
    return t(f"house.ordinal.{number}", lang)


def weekday(vara: int, lang: str) -> str:
    """Vara 1 = Sunday."""
    return t(f"weekday.{WEEKDAY_KEYS[(vara - 1) % 7]}", lang)


def life_area(key: str, lang: str) -> str:
    return t(f"life_area.{key}", lang)


def hindu_date(panchang: Mapping[str, Any], lang: str) -> str:
    """'Kartika Shukla Pratipada' style label from a panchang (dict or model
    dump): the month shown, paksha and the tithi prevailing at sunrise."""
    month = panchang["month"]
    m = t(str(month["key"]), lang)
    if month.get("adhika"):
        m = t("panchang.adhika_month", lang, month=m)
    tithi_key = str(panchang["tithis"][0]["key"])
    return t("panchang.hindu_date", lang, month=m, tithi=t(tithi_key, lang))
