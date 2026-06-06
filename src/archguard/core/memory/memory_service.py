"""Memory module facade over repository."""

from __future__ import annotations

from archguard.core.models.analysis import Recommendation
from archguard.core.models.memory import HistoryEntry, IssueRecord, SolutionRecord
from archguard.infrastructure.persistence.sqlite_repository import SQLiteRepository


class MemoryService:
    def __init__(self, repository: SQLiteRepository) -> None:
        self._repo = repository

    def save_issue(self, issue: IssueRecord) -> int:
        return self._repo.save_issue(issue)

    def get_recent_issues(self, limit: int = 10) -> list[IssueRecord]:
        return self._repo.get_recent_issues(limit)

    def save_solution(self, solution: SolutionRecord) -> int:
        return self._repo.save_solution(solution)

    def get_solutions_for_issue(self, issue_id: int) -> list[SolutionRecord]:
        return self._repo.get_solutions_for_issue(issue_id)

    def record_action(self, entry: HistoryEntry) -> int:
        return self._repo.save_action(entry)

    def get_action_history(self, limit: int = 50) -> list[HistoryEntry]:
        return self._repo.get_action_history(limit)

    def save_recommendation(
        self,
        recommendation: Recommendation,
        model_name: str,
        issue_id: int | None = None,
    ) -> int:
        return self._repo.save_recommendation(recommendation, model_name, issue_id)

    def save_analysis_session(
        self,
        user_query: str | None,
        model_name: str,
        metrics_json: str,
        logs_excerpt: str,
        raw_response: str,
        parsed_json: str,
        duration_ms: int,
    ) -> int:
        return self._repo.save_analysis_session(
            user_query,
            model_name,
            metrics_json,
            logs_excerpt,
            raw_response,
            parsed_json,
            duration_ms,
        )
