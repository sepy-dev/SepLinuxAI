"""SQLite implementation of IMemoryRepository."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from archguard.core.models.analysis import Recommendation
from archguard.core.models.memory import HistoryEntry, IssueRecord, IssueStatus, SolutionRecord
from archguard.infrastructure.persistence.database import Database

logger = logging.getLogger(__name__)


class SQLiteRepository:
    def __init__(self, database: Database) -> None:
        self._db = database

    def save_issue(self, issue: IssueRecord) -> int:
        cur = self._db.connection.execute(
            """
            INSERT INTO issues (title, description, severity, category, detected_at,
                                resolved_at, status, source, snapshot_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                issue.title,
                issue.description,
                issue.severity,
                issue.category,
                Database.dt_to_str(issue.detected_at),
                Database.dt_to_str(issue.resolved_at) if issue.resolved_at else None,
                issue.status.value,
                issue.source,
                issue.snapshot_json,
            ),
        )
        self._db.connection.commit()
        return int(cur.lastrowid)

    def get_recent_issues(self, limit: int = 10) -> list[IssueRecord]:
        rows = self._db.connection.execute(
            """
            SELECT * FROM issues ORDER BY detected_at DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [self._row_to_issue(row) for row in rows]

    def save_solution(self, solution: SolutionRecord) -> int:
        cur = self._db.connection.execute(
            """
            INSERT INTO solutions (issue_id, summary, steps_json, effectiveness,
                                   created_at, created_by)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                solution.issue_id,
                solution.summary,
                json.dumps(solution.steps),
                solution.effectiveness,
                Database.dt_to_str(solution.created_at),
                solution.created_by,
            ),
        )
        self._db.connection.commit()
        return int(cur.lastrowid)

    def get_solutions_for_issue(self, issue_id: int) -> list[SolutionRecord]:
        rows = self._db.connection.execute(
            "SELECT * FROM solutions WHERE issue_id = ? ORDER BY created_at DESC",
            (issue_id,),
        ).fetchall()
        return [self._row_to_solution(row) for row in rows]

    def save_action(self, entry: HistoryEntry) -> int:
        cur = self._db.connection.execute(
            """
            INSERT INTO action_history (action_type, target, command_text, status,
                                        user_approved, output_stdout, output_stderr,
                                        error_message, requested_at, executed_at, duration_ms)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry.action_type,
                entry.target,
                entry.command_text,
                entry.status,
                1 if entry.user_approved else 0,
                entry.output_stdout,
                entry.output_stderr,
                entry.error_message,
                Database.dt_to_str(entry.requested_at),
                Database.dt_to_str(entry.executed_at) if entry.executed_at else None,
                entry.duration_ms,
            ),
        )
        self._db.connection.commit()
        return int(cur.lastrowid)

    def get_action_history(self, limit: int = 50) -> list[HistoryEntry]:
        rows = self._db.connection.execute(
            "SELECT * FROM action_history ORDER BY requested_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [self._row_to_history(row) for row in rows]

    def save_recommendation(
        self,
        recommendation: Recommendation,
        model_name: str,
        issue_id: int | None = None,
    ) -> int:
        cur = self._db.connection.execute(
            """
            INSERT INTO ai_recommendations (issue_id, title, explanation, proposed_action,
                                            action_payload, risk_level, status, model_name,
                                            created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                issue_id,
                recommendation.title,
                recommendation.explanation,
                recommendation.proposed_action,
                json.dumps(recommendation.action_payload),
                recommendation.risk_level.value,
                model_name,
                Database.dt_to_str(datetime.now(timezone.utc)),
            ),
        )
        self._db.connection.commit()
        return int(cur.lastrowid)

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
        cur = self._db.connection.execute(
            """
            INSERT INTO analysis_sessions (user_query, model_name, metrics_json, logs_excerpt,
                                           raw_response, parsed_json, duration_ms, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_query,
                model_name,
                metrics_json,
                logs_excerpt,
                raw_response,
                parsed_json,
                duration_ms,
                Database.dt_to_str(datetime.now(timezone.utc)),
            ),
        )
        self._db.connection.commit()
        return int(cur.lastrowid)

    def _row_to_issue(self, row) -> IssueRecord:
        return IssueRecord(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            severity=row["severity"],
            category=row["category"],
            detected_at=Database.str_to_dt(row["detected_at"]) or datetime.now(timezone.utc),
            resolved_at=Database.str_to_dt(row["resolved_at"]),
            status=IssueStatus(row["status"]),
            source=row["source"],
            snapshot_json=row["snapshot_json"],
        )

    def _row_to_solution(self, row) -> SolutionRecord:
        return SolutionRecord(
            id=row["id"],
            issue_id=row["issue_id"],
            summary=row["summary"],
            steps=json.loads(row["steps_json"]),
            effectiveness=row["effectiveness"],
            created_at=Database.str_to_dt(row["created_at"]) or datetime.now(timezone.utc),
            created_by=row["created_by"],
        )

    def _row_to_history(self, row) -> HistoryEntry:
        return HistoryEntry(
            id=row["id"],
            action_type=row["action_type"],
            target=row["target"],
            command_text=row["command_text"],
            status=row["status"],
            user_approved=bool(row["user_approved"]),
            output_stdout=row["output_stdout"],
            output_stderr=row["output_stderr"],
            error_message=row["error_message"],
            requested_at=Database.str_to_dt(row["requested_at"]) or datetime.now(timezone.utc),
            executed_at=Database.str_to_dt(row["executed_at"]),
            duration_ms=row["duration_ms"],
        )
