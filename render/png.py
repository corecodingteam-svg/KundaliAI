"""PNG export of chart SVGs via CairoSVG (optional extra ``render``).

CairoSVG needs the system Cairo library (installed in the API and console
images). Cairo cannot shape scripts like Devanagari, so charts are rendered
for PNG with their labels as HarfBuzz-shaped outlines (render.outline,
``uharfbuzz``) and need no system fonts. Where Cairo or HarfBuzz is missing
(e.g. a Mac without ``brew install cairo``) :class:`PngUnavailableError` is raised
and callers offer SVG only.
"""

from __future__ import annotations

SCALES = (1, 2, 3)


class PngUnavailableError(RuntimeError):
    """CairoSVG or the Cairo system library is not installed."""


def svg_to_png(svg: str, scale: int = 1) -> bytes:
    """Rasterise an SVG at 1x, 2x or 3x."""
    if scale not in SCALES:
        raise ValueError(f"scale must be one of {SCALES}")
    try:
        import cairosvg
    except (ImportError, OSError) as exc:  # OSError: libcairo not found
        raise PngUnavailableError(str(exc)) from exc
    out = cairosvg.svg2png(bytestring=svg.encode("utf-8"), scale=scale)
    if not isinstance(out, bytes):
        raise PngUnavailableError("cairosvg returned no data")
    return out


def chart_png(chart: object, varga: object = None, scale: int = 1, **options: object) -> bytes:
    """PNG of a chart: labels shaped with HarfBuzz and drawn as outlines
    (render.outline), then rasterised by CairoSVG."""
    from render.chart_svg import render_chart
    from render.outline import OutlineUnavailableError

    try:
        svg = render_chart(chart, varga, text_mode="paths", **options)  # type: ignore[arg-type]
    except OutlineUnavailableError as exc:
        raise PngUnavailableError(str(exc)) from exc
    return svg_to_png(svg, scale)


def available() -> bool:
    try:
        import cairosvg  # noqa: F401
    except (ImportError, OSError):
        return False
    from render.outline import available as outlines

    return outlines()
