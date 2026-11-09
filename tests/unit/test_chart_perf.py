"""Performance budget: build_chart under 20 ms.

Detailed stats:  uv run pytest tests/unit/test_chart_perf.py --benchmark-enable
"""

import statistics
import time as clock
from datetime import date, time

from pytest_benchmark.fixture import BenchmarkFixture

from engine.chart import build_chart
from engine.models import BirthInput

BUDGET_S = 0.020
BIRTH = BirthInput(
    local_date=date(1990, 5, 15),
    local_time=time(10, 30),
    tz_name="Asia/Kolkata",
    latitude=26.8467,
    longitude=80.9462,
)


def test_build_chart_under_20ms(benchmark: BenchmarkFixture) -> None:
    benchmark(build_chart, BIRTH)
    timings = []
    for _ in range(100):
        t0 = clock.perf_counter()
        build_chart(BIRTH)
        timings.append(clock.perf_counter() - t0)
    p95 = statistics.quantiles(timings, n=20)[-1]
    assert p95 < BUDGET_S, f"p95 build_chart {p95 * 1000:.2f} ms exceeds 20 ms"
