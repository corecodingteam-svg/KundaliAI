"""Rule discovery: **interface and review queue only** (implementation is
post-launch, CLAUDE.md Step 13).

A discoverer proposes candidate combinations from a training snapshot.
Candidates only ever go to the admin review queue
(``review_queue_items``, kind ``rule_candidate``); approving one records the
decision, and an astrologer writes any new rule into rules/library by hand.
Nothing here can add, enable or reweight a rule.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class RuleCandidate:
    description: str
    event_family: str
    condition: dict[str, Any]  # proposed rules.dsl condition (not validated here)
    support: int  # people in which it was seen
    lift: float  # event rate in windows vs family base rate
    snapshot_hash: str


class RuleDiscoverer(Protocol):
    """Post-launch: mines a snapshot for candidate rules."""

    def propose(self, snapshot: Any) -> list[RuleCandidate]: ...


class NoDiscovery:
    """Launch implementation: proposes nothing."""

    def propose(self, snapshot: Any) -> list[RuleCandidate]:
        return []


def submit(session: Any, candidates: list[RuleCandidate]) -> int:
    """Queue candidates for admin review; returns how many were queued."""
    from db.repositories import LearningRepo

    repo = LearningRepo(session)
    for c in candidates:
        repo.enqueue("rule_candidate", asdict(c))
    return len(candidates)
