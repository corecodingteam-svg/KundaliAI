"""Script-safe text utilities: NFC, grapheme clusters, truncation, digits.

Every string that leaves the i18n layer is NFC-normalised. Truncation never
splits a grapheme cluster, so Devanagari conjuncts (क्ष, त्र), vowel signs,
nukta forms, emoji sequences and Urdu diacritics stay intact.

The grapheme segmentation follows the parts of Unicode UAX #29 that matter
for Indian and Perso-Arabic scripts without an extra dependency:

* combining marks (Mn, Mc, Me), ZWJ/ZWNJ and variation selectors extend the
  previous cluster (GB9, GB9a);
* a virama followed by a letter joins it into the same cluster (GB9c,
  Indic conjuncts);
* anything after a ZWJ joins (GB11, emoji ZWJ sequences);
* CR LF is one cluster (GB3); regional-indicator pairs form one flag (GB12/13).
"""

from __future__ import annotations

import unicodedata
from collections.abc import Iterator

ZWJ, ZWNJ = "‍", "‌"
ELLIPSIS = "…"

# Unicode digit zero of each CLDR numbering system we may need (digits are
# contiguous from zero in all of these).
NUMERAL_ZEROS: dict[str, int] = {
    "latn": 0x30,
    "deva": 0x966,  # Hindi, Marathi, Nepali, Sanskrit, Konkani, Maithili, Dogri, Bodo
    "beng": 0x9E6,  # Bengali, Assamese, Manipuri (Bengali script)
    "guru": 0xA66,  # Punjabi (Gurmukhi)
    "gujr": 0xAE6,
    "orya": 0xB66,
    "taml": 0xBE6,
    "telu": 0xC66,
    "knda": 0xCE6,
    "mlym": 0xD66,
    "arabext": 0x6F0,  # Urdu, Kashmiri (Extended Arabic-Indic)
    "arab": 0x660,  # Sindhi (Arabic-Indic)
    "olck": 0x1C50,  # Santali (Ol Chiki)
    "mtei": 0xABF0,  # Manipuri (Meetei Mayek)
}


def nfc(text: str) -> str:
    """NFC-normalise (idempotent)."""
    return unicodedata.normalize("NFC", text)


def _is_virama(ch: str) -> bool:
    return unicodedata.combining(ch) == 9  # canonical combining class "Virama"


def _extends(ch: str) -> bool:
    cat = unicodedata.category(ch)
    return (
        cat in ("Mn", "Mc", "Me")
        or ch in (ZWJ, ZWNJ)
        or 0xFE00 <= ord(ch) <= 0xFE0F  # variation selectors
        or 0x1F3FB <= ord(ch) <= 0x1F3FF  # emoji skin-tone modifiers
        or 0xE0020 <= ord(ch) <= 0xE007F  # tag characters
    )


def _regional(ch: str) -> bool:
    return 0x1F1E6 <= ord(ch) <= 0x1F1FF


def graphemes(text: str) -> Iterator[str]:
    """Yield user-perceived characters (extended grapheme clusters)."""
    text = nfc(text)
    i, n = 0, len(text)
    while i < n:
        j = i + 1
        if text[i] == "\r" and j < n and text[j] == "\n":
            yield text[i : j + 1]
            i = j + 1
            continue
        ri_run = _regional(text[i])
        while j < n:
            ch, prev = text[j], text[j - 1]
            if (
                _extends(ch)
                or prev == ZWJ
                or (_is_virama(prev) and unicodedata.category(ch) == "Lo")
            ):
                j += 1
                continue
            if ri_run and _regional(ch) and j - i == 1:
                j += 1
                ri_run = False
                continue
            break
        yield text[i:j]
        i = j


def grapheme_len(text: str) -> int:
    """Number of user-perceived characters."""
    return sum(1 for _ in graphemes(text))


def truncate(text: str, limit: int, ellipsis: str = ELLIPSIS) -> str:
    """Shorten to at most ``limit`` grapheme clusters (ellipsis included),
    never splitting a cluster. Prefers a word boundary in the last 30%."""
    if limit <= 0:
        return ""
    clusters = list(graphemes(text))
    if len(clusters) <= limit:
        return nfc(text)
    keep = max(0, limit - len(ellipsis))
    head = clusters[:keep]
    spaces = [k for k, c in enumerate(head) if c.isspace()]
    if spaces and spaces[-1] >= int(keep * 0.7):
        head = head[: spaces[-1]]
    return "".join(head).rstrip() + ellipsis


def to_digits(text: str, system: str) -> str:
    """Replace ASCII digits with the digits of a CLDR numbering system
    (unknown systems leave the text unchanged)."""
    zero = NUMERAL_ZEROS.get(system)
    if zero is None or zero == 0x30:
        return text
    return text.translate({0x30 + d: zero + d for d in range(10)})


def is_rtl_text(text: str) -> bool:
    """True if the first strong directional character is right-to-left."""
    for ch in text:
        bidi = unicodedata.bidirectional(ch)
        if bidi in ("R", "AL"):
            return True
        if bidi == "L":
            return False
    return False
