"""Jaimini Chara dasha (sign-based). **Post-launch**: interface only."""

from __future__ import annotations

from engine.models import Chart, Dasha, DashaSettings


def chara(chart: Chart, settings: DashaSettings | None = None) -> Dasha:
    """Chara dasha periods (signs as lords). Scheduled post-launch."""
    raise NotImplementedError("Chara dasha is scheduled post-launch (CLAUDE.md Step 4)")
