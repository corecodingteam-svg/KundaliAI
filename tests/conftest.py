"""Shared pytest hooks."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from _pytest.terminal import TerminalReporter


def pytest_terminal_summary(terminalreporter: TerminalReporter) -> None:
    """Make it impossible to mistake self-generated golden charts for verification."""
    from tests.golden.schema import load_cases

    cases = load_cases()
    if not cases:
        return
    self_gen = sum(c.self_generated for c in cases)
    independent = len(cases) - self_gen
    tr = terminalreporter
    tr.section("golden reference set (D1, vargas, dashas)")
    tr.write_line(f"independent references (JHora / Drik / AstroSage): {independent}")
    tr.write_line(
        f"cases with varga signs: {sum(any(b.vargas for b in c.expected.values()) for c in cases)}, "
        f"with dasha dates: {sum(bool(c.dashas) for c in cases)}"
    )
    if self_gen:
        tr.write_line(
            f"SELF-GENERATED cases: {self_gen}. These come from Swiss Ephemeris itself and "
            "check our wrapper code only. They are NOT independent verification.",
            yellow=True,
            bold=True,
        )
