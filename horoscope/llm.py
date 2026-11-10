"""Optional LLM rephrasing of horoscope text, behind a strict fact guard.

Off by default (``KUNDALI_LLM_REPHRASE=false``, config flag ``llm.rephrase``).
When on, only the template text (already filled with engine facts) is sent,
with an instruction to reword it in the same language without adding
anything. The reply is **rejected** (and the template text kept) when it:

* adds a number or date (any digits, month names) not in the input;
* names a planet, sign or life area not in the input;
* is in the wrong script for the language (e.g. Latin text for Hindi);
* contains a banned phrase, is empty, or is much longer than the input;
* the API call fails or is refused.

Accepted and rejected counts are kept and the rejection rate is logged
(CLAUDE.md Part 3, rule 5: the LLM may only rephrase engine facts).
"""

from __future__ import annotations

import logging
import re
import threading
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import lru_cache

from babel.dates import get_month_names

from content.checks import banned_hits, load_banned
from content.i18n import catalog
from content.icu import babel_locale
from content.text import nfc

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-opus-5-5"
MAX_GROWTH = 1.6  # reply may be at most 60% longer than the input
_DIGITS = re.compile(r"[0-9०-९۰-۹٠-٩]+")
SYSTEM_PROMPT = (  # i18n: ignore (LLM instruction, never shown)
    "You polish short horoscope texts for a mobile app. Rewrite the user's text so it "
    "reads naturally and warmly, in the same language and script. Keep every fact "
    "exactly: do not add, remove or change any planet, sign, life area, date, number or "
    "time, and do not add predictions, certainty, health claims or advice. Reply with "
    "the rewritten text only."
)

Complete = Callable[[str, str], str]  # (system, text) -> reply


def _norm_digits(s: str) -> str:
    return "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in s)


@lru_cache(maxsize=32)
def _vocabulary(lang: str) -> dict[str, frozenset[str]]:
    """Lower-cased names a reply must not introduce, per category."""
    cat = catalog()
    out: dict[str, set[str]] = {"planet": set(), "sign": set(), "area": set(), "month": set()}
    for code in {lang, "en"}:
        for key, value in cat.pack(code).items():
            if key.startswith("planet."):
                out["planet"].add(value)
            elif key.startswith("sign."):
                out["sign"].add(value)
            elif key.startswith(("life_area.", "life_area_lower.")):
                out["area"].add(value)
            elif key.startswith("llm_terms.area."):
                out["area"] |= {w.strip() for w in value.split(",") if w.strip()}
        for width in ("wide", "abbreviated"):
            out["month"] |= set(
                get_month_names(width, locale=babel_locale(cat.info(code).babel)).values()
            )
    return {k: frozenset(v.lower() for v in vs if len(v) > 1) for k, vs in out.items()}


def facts(text: str, lang: str) -> dict[str, set[str]]:
    """Facts mentioned in a text: numbers, months, planets, signs, life areas."""
    low = nfc(text).lower()
    found = {"number": set(_DIGITS.findall(_norm_digits(low)))}
    for category, words in _vocabulary(lang).items():
        found[category] = {
            w
            for w in words
            if (re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low) if w.isascii() else w in low)
        }
    return found


def script_ok(text: str, lang: str) -> bool:
    """Letters are mostly in the language's script (and never in another)."""
    script = catalog().info(lang).script
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    deva = sum(1 for c in letters if "ऀ" <= c <= "ॿ")
    latin = sum(1 for c in letters if c.isascii())
    if script == "Deva":
        return deva / len(letters) >= 0.6
    if script == "Latn":
        return latin / len(letters) >= 0.9
    return latin / len(letters) < 0.5  # other scripts: at least not mostly Latin


def check(original: str, reply: str, lang: str) -> str | None:
    """Reason to reject ``reply`` as a rephrasing of ``original``, or None."""
    reply = reply.strip()
    if not reply:
        return "empty"
    if len(reply) > MAX_GROWTH * len(original) + 20:
        return "too_long"
    if not script_ok(reply, lang):
        return "wrong_script"
    lists, _ = load_banned()
    if banned_hits(reply, lang, lists):
        return "banned_phrase"
    before, after = facts(original, lang), facts(reply, lang)
    for category in ("number", "month", "planet", "sign", "area"):
        if after[category] - before[category]:
            return f"adds_{category}"
    return None


@dataclass
class Rephraser:
    """Rewords template text through ``complete`` and keeps it only if it
    passes :func:`check`. Thread-safe counters."""

    complete: Complete
    enabled: bool = True
    accepted: int = 0
    rejected: int = 0
    reasons: dict[str, int] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def rephrase(self, text: str, lang: str) -> tuple[str, bool]:
        """(text to use, True if the LLM version was used)."""
        if not self.enabled or not text.strip():
            return text, False
        try:
            reply = nfc(self.complete(SYSTEM_PROMPT, text))
            reason = check(text, reply, lang)
        except Exception as exc:
            reason = f"error:{type(exc).__name__}"
            reply = text
        with self._lock:
            if reason is None:
                self.accepted += 1
            else:
                self.rejected += 1
                self.reasons[reason] = self.reasons.get(reason, 0) + 1
            total = self.accepted + self.rejected
            rate = self.rejected / total
        if reason is not None:
            logger.warning(
                "llm rephrase rejected (%s); rejection rate %.1f%% of %d", reason, 100 * rate, total
            )
            return text, False
        return reply.strip(), True

    @property
    def rejection_rate(self) -> float:
        total = self.accepted + self.rejected
        return self.rejected / total if total else 0.0


def anthropic_complete(model: str = DEFAULT_MODEL, timeout: float = 20.0) -> Complete:
    """A ``complete`` function backed by the Claude API (``anthropic`` package,
    optional extra ``llm``; credentials from the environment)."""
    import anthropic  # optional dependency, imported only when the flag is on

    client = anthropic.Anthropic(timeout=timeout, max_retries=1)

    def complete(system: str, text: str) -> str:
        msg = client.messages.create(
            model=model,
            max_tokens=2000,
            system=system,
            messages=[{"role": "user", "content": text}],
            extra_body={"output_config": {"effort": "low"}},
        )
        if msg.stop_reason == "refusal":
            raise RuntimeError("refused")
        return "".join(b.text for b in msg.content if b.type == "text")

    return complete


_DEFAULT: Rephraser | None = None


def default_rephraser(enabled: bool, model: str = DEFAULT_MODEL) -> Rephraser | None:
    """Process-wide rephraser when the flag is on; None when off."""
    global _DEFAULT  # noqa: PLW0603
    if not enabled:
        return None
    if _DEFAULT is None:
        _DEFAULT = Rephraser(anthropic_complete(model))
    return _DEFAULT
