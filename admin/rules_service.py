"""Admin services for the rule library (the HTTP API arrives in Stage 8).

Every change to a rule's enabled flag or weight creates a new immutable
ruleset version ("<library version>+r<n>") and an audit-log entry.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from db.repositories import LibraryRule, RuleRepo
from rules.dsl import Library
from rules.findings import Override, default_library


@dataclass(frozen=True)
class RuleRow:
    """A rule as shown to admins."""

    id: str
    family: str
    enabled: bool
    base_weight: float
    weight: float
    version: str


def sync_rules(session: Session, library: Library | None = None, actor: str = "system") -> str:
    """Load rules/library into the database; returns the current ruleset version."""
    lib = library or default_library()
    rules = [
        LibraryRule(r.spec.id, r.spec.family, r.yaml_source, r.spec.base_weight, r.spec.version)
        for r in lib.rules
    ]
    return RuleRepo(session).sync_library(rules, lib.version, actor).id


def list_rules(session: Session, family: str | None = None) -> list[RuleRow]:
    """Rules with their current weights and flags."""
    return [
        RuleRow(r.id, r.family, r.enabled, r.base_weight, r.current_weight, r.version)
        for r in RuleRepo(session).list(family)
    ]


def set_rule_enabled(session: Session, rule_id: str, enabled: bool, actor: str) -> str:
    """Enable or disable a rule; returns the new ruleset version."""
    return RuleRepo(session).update(rule_id, actor, enabled=enabled).id


def set_rule_weight(session: Session, rule_id: str, weight: float, actor: str) -> str:
    """Change a rule's weight (0-1); returns the new ruleset version."""
    return RuleRepo(session).update(rule_id, actor, weight=weight).id


def current_overrides(session: Session) -> tuple[str, dict[str, Override]]:
    """(ruleset version, per-rule overrides) for build_findings."""
    repo = RuleRepo(session)
    version = repo.current_version()
    if version is None:
        raise LookupError("no ruleset version: run sync_rules first")
    overrides = {
        rid: Override(enabled=bool(v["enabled"]), weight=float(v["weight"]))
        for rid, v in version.snapshot.items()
    }
    return version.id, overrides
