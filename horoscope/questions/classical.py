"""Benchmark C: classical rules of thumb for timing (config
``classical_v1.yaml``). Places windows of the same lengths as the engine's
top 3 on the months the simple rules favour, like the random and age-based
baselines (horoscope.questions.backtest), so a hit rate can be compared."""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from engine.constants import SIGN_LORDS
from engine.models import Chart, Planet
from horoscope.questions.timing import Month, _aspects

CONFIG = Path(__file__).resolve().parent / "config" / "classical_v1.yaml"


@dataclass(frozen=True)
class ClassicalTopic:
    house: int
    karakas: tuple[str, ...]


@dataclass(frozen=True)
class ClassicalConfig:
    version: str
    weights: dict[str, float]
    topics: dict[str, ClassicalTopic]


@lru_cache(maxsize=1)
def load_classical(path: str | None = None) -> ClassicalConfig:
    data = yaml.safe_load(Path(path or CONFIG).read_text(encoding="utf-8"))
    return ClassicalConfig(
        version=data["version"],
        weights=dict(data["weights"]),
        topics={
            k: ClassicalTopic(int(v["house"]), tuple(v["karakas"]))
            for k, v in data["topics"].items()
        },
    )


def significators(chart: Chart, topic: str, cfg: ClassicalConfig | None = None) -> set[str]:
    """Lord of the topic house (from the Lagna), planets in it, karakas."""
    tp = (cfg or load_classical()).topics[topic]
    sign = (chart.lagna.sign + tp.house - 2) % 12 + 1
    out = {SIGN_LORDS[sign].value, *tp.karakas}
    out |= {p.planet.value for p in chart.planets if p.house == tp.house}
    return out


def month_values(
    chart: Chart, topic: str, months: list[Month], cfg: ClassicalConfig | None = None
) -> list[float]:
    cfg = cfg or load_classical()
    if topic not in cfg.topics:
        return [0.0] * len(months)
    sig = significators(chart, topic, cfg)
    w = cfg.weights
    house_sign = (chart.lagna.sign + cfg.topics[topic].house - 2) % 12 + 1
    out = []
    for m in months:
        maha, antar = m.dasha[0], m.dasha[1]
        v = w["antar"] * (antar in sig) + w["maha"] * (maha in sig)
        if house_sign in _aspects(Planet.JUPITER, m.jupiter_sign, chart.settings):
            v += w["jupiter"]
        out.append(v)
    return out


def jittered(values: list[float], seed: str) -> list[float]:
    """Break ties at random (deterministic per case): whole dasha periods
    share one value, and ties would otherwise go to the earliest months."""
    rng = random.Random(seed)  # noqa: S311 (tie-break, not security)
    return [v + rng.random() * 1e-6 for v in values]
