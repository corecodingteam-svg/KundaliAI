#!/usr/bin/env python3
"""Fail if user-facing text is hard-coded instead of going through i18n.

    uv run python scripts/check_hardcoded_text.py          # exit 1 on findings

Scans the code that produces anything a user or tester reads (API, rules,
content, console, horoscope, render, engine) for string literals that look
like English prose (two or more words, or any literal shown by a Streamlit
call). These are ignored because they are not user-facing:

* docstrings; arguments of ``raise``, logging, ``warnings.warn``, argparse;
* ``description=`` / ``summary=`` / ``examples=`` / ``help=`` keyword
  arguments (API documentation for developers);
* files that only build developer documentation (OpenAPI examples);
* a line ending in ``# i18n: ignore`` (state why on the same line).

CLAUDE.md Part 3, rule 6: no hard-coded user-facing text.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAN = ("api", "rules", "content", "tools/console", "horoscope", "render", "engine")
SKIP_FILES = {
    "api/examples.py",  # OpenAPI example data (sample people and places)
    "api/openapi.py",  # OpenAPI document assembly
    "content/checks.py",  # CI report text for developers and translators
}
DOC_KWARGS = {"description", "summary", "examples", "help", "title", "deprecated", "pattern"}
LOG_NAMES = {"logger", "logging", "log", "warnings"}
ST_UI = {
    "title", "header", "subheader", "caption", "write", "markdown", "text", "info", "error",
    "warning", "success", "button", "form_submit_button", "text_input", "text_area",
    "number_input", "date_input", "selectbox", "radio", "checkbox", "metric", "expander",
    "download_button", "file_uploader", "tabs", "Page", "set_page_config", "toast",
}  # fmt: skip
PROSE = re.compile(r"[A-Za-z][a-z]+(?:[ ,;:'\u2019-]+[A-Za-z][A-Za-z]*){1,}")
IGNORE = "# i18n: ignore"


def _is_prose(text: str) -> bool:
    t = text.strip()
    if not t or "{{" in t or t.startswith("<"):  # Jinja source / markup
        return False
    if re.fullmatch(r"[\w.\-/:%#*`<>=\[\](){}|+&@$^!?\"' ]*", t) and " " not in t:
        return False  # identifiers, keys, paths, format codes
    return bool(PROSE.search(t))


class _Visitor(ast.NodeVisitor):
    def __init__(self, path: str, lines: list[str]) -> None:
        self.path, self.lines = path, lines
        self.found: list[tuple[int, str]] = []
        self._skip: set[int] = set()  # id() of nodes inside ignored contexts
        self._stmts: list[ast.stmt] = []  # enclosing statements (for the ignore marker)

    def visit(self, node: ast.AST) -> None:
        if isinstance(node, ast.stmt):
            self._stmts.append(node)
            try:
                super().visit(node)
            finally:
                self._stmts.pop()
        else:
            super().visit(node)

    def _mark(self, node: ast.AST) -> None:
        for sub in ast.walk(node):
            self._skip.add(id(sub))

    def visit_Module(self, node: ast.Module) -> None:  # noqa: N802
        self._docstrings(node)
        self.generic_visit(node)

    def _docstrings(self, node: ast.AST) -> None:
        body = getattr(node, "body", None)
        if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
            self._mark(body[0])

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:  # noqa: N802
        self._docstrings(node)
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef  # type: ignore[assignment]  # noqa: N815

    def visit_ClassDef(self, node: ast.ClassDef) -> None:  # noqa: N802
        self._docstrings(node)
        self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> None:  # noqa: N802
        self._mark(node)

    def visit_Assert(self, node: ast.Assert) -> None:  # noqa: N802
        self._mark(node)

    def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
        f = node.func
        base = f.value if isinstance(f, ast.Attribute) else None
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if isinstance(base, ast.Name) and base.id in LOG_NAMES:
            self._mark(node)
        if name in ("add_argument", "ArgumentParser", "RuleError", "StoreError", "ApiError"):
            self._mark(node)
        for kw in node.keywords:
            if kw.arg in DOC_KWARGS:
                self._mark(kw.value)
        if isinstance(base, ast.Name) and base.id == "st" and name in ST_UI:
            for arg in node.args[:1]:
                self._literal_ui(arg)
        self.generic_visit(node)

    def _literal_ui(self, arg: ast.AST) -> None:
        if (
            isinstance(arg, ast.Constant)
            and isinstance(arg.value, str)
            and re.search(r"[A-Za-z]{2,}", arg.value)
        ):
            self._report(arg, arg.value)
            self._skip.add(id(arg))

    def visit_Constant(self, node: ast.Constant) -> None:  # noqa: N802
        if id(node) in self._skip or not isinstance(node.value, str):
            return
        if _is_prose(node.value):
            self._report(node, node.value)

    def visit_JoinedStr(self, node: ast.JoinedStr) -> None:  # noqa: N802
        if id(node) in self._skip:
            return
        text = " ".join(
            v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str)
        )
        for v in node.values:
            self._skip.add(id(v))
        if _is_prose(text):
            self._report(node, text)
        self.generic_visit(node)

    def _report(self, node: ast.AST, text: str) -> None:
        line = getattr(node, "lineno", 0)
        end = getattr(node, "end_lineno", line) or line
        # Innermost enclosing statement (a multi-line call formatted by black).
        stmt = next(
            (
                s
                for s in reversed(self._stmts)
                if not isinstance(
                    s, ast.FunctionDef | ast.ClassDef | ast.If | ast.For | ast.With | ast.Try
                )
            ),
            None,
        )
        if stmt is not None:
            line, end = min(line, stmt.lineno), max(end, stmt.end_lineno or end)
        if any(IGNORE in self.lines[i - 1] for i in range(line, end + 1)):
            return
        self.found.append((line, text.strip()[:70]))


def scan(paths: list[Path] | None = None) -> list[str]:
    """Findings as 'path:line: text'."""
    files = paths or [
        p for d in SCAN for p in sorted((ROOT / d).rglob("*.py")) if "__pycache__" not in p.parts
    ]
    out: list[str] = []
    for p in files:
        rel = p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)
        if rel in SKIP_FILES:
            continue
        src = p.read_text(encoding="utf-8")
        v = _Visitor(rel, src.splitlines())
        v.visit(ast.parse(src))
        out += [f"{rel}:{line}: {text!r}" for line, text in v.found]
    return out


def main() -> int:
    """Entry point."""
    found = scan()
    for f in found:
        print(f)
    if found:
        print(
            f"\n{len(found)} hard-coded user-facing string(s). Move them to "
            "content/i18n/<lang>/*.yaml and use t(), or mark a non-user-facing line "
            "with '# i18n: ignore' and a reason.",
            file=sys.stderr,
        )
        return 1
    print("no hard-coded user-facing text found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
