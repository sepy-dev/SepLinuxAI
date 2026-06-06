"""Memory repository interface."""

from __future__ import annotations

from typing import Protocol

from archguard.core.models.analysis import Recommendation
from archguard.core.models.memory import HistoryEntry, IssueRecord, SolutionRecord


class IMemoryRepository(Protocol):
    def save_issue(self, issue: IssueRecord) -> int: ...
    def get_recent_issues(self, limit: int = 10) -> list[IssueRecord]: ...
    def save_solution(self, solution: SolutionRecord) -> int: ...
    def get_solutions_for_issue(self, issue_id: int) -> list[SolutionRecord]: ...
    def save_action(self, entry: HistoryEntry) -> int: ...
    def get_action_history(self, limit: int = 50) -> list[HistoryEntry]: ...
    def save_recommendation(
        self,
        recommendation: Recommendation,
        model_name: str,
        issue_id: int | None = None,
    ) -> int: ...
    def save_analysis_session(
        self,
        user_query: str | None,
        model_name: str,
        metrics_json: str,
        logs_excerpt: str,
        raw_response: str,
        parsed_json: str,
        duration_ms: int,
    ) -> int: ...
