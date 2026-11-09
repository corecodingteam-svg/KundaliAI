"""Guard CLAUDE.md rule 3: ``engine/`` has no DB, network, clock or randomness."""

import ast
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[2] / "engine"

FORBIDDEN_MODULES = {
    "random",
    "secrets",
    "socket",
    "urllib",
    "http",
    "requests",
    "httpx",
    "sqlalchemy",
    "psycopg",
    "redis",
    "celery",
    "fastapi",
    "api",
    "db",
    "workers",
}
# Attribute calls that read the clock.
FORBIDDEN_CALLS = {"now", "today", "utcnow", "time", "time_ns", "monotonic", "perf_counter"}


def _violations(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[str] = []
    for node in ast.walk(tree):
        line = getattr(node, "lineno", 0)
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module]
        found += [
            f"{path.name}:{line} imports {n}" for n in names if n.split(".")[0] in FORBIDDEN_MODULES
        ]
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in FORBIDDEN_CALLS
        ):
            found.append(f"{path.name}:{line} calls .{node.func.attr}()")
    return found


def test_engine_is_pure() -> None:
    files = sorted(ENGINE.rglob("*.py"))
    assert files, "engine/ has no python files"
    problems = [v for f in files for v in _violations(f)]
    assert not problems, "engine purity violations:\n" + "\n".join(problems)
