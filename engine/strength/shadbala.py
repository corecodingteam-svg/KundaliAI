"""Shadbala and Bhava Bala (BPHS, Shadbala chapters). **Post-launch**: interface only."""

from __future__ import annotations

from engine.models import Chart, Planet


def shadbala(chart: Chart) -> dict[Planet, float]:
    """Six-fold strength of the seven planets, in rupas. Scheduled post-launch."""
    raise NotImplementedError("Shadbala is scheduled post-launch (CLAUDE.md Step 6)")


def bhava_bala(chart: Chart) -> dict[int, float]:
    """House strength for houses 1-12, in rupas. Scheduled post-launch."""
    raise NotImplementedError("Bhava Bala is scheduled post-launch (CLAUDE.md Step 6)")
