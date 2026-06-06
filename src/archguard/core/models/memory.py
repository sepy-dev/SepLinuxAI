"""Persistent memory entity models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class IssueStatus(str, Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    IGNORED = "ignored"


@dataclass
class IssueRecord:
    title: str
    description: str
    severity: str
    category: str
    source: str
    id: int | None = None
    detected_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    resolved_at: datetime | None = None
    status: IssueStatus = IssueStatus.OPEN
    snapshot_json: str | None = None


@dataclass
class SolutionRecord:
    issue_id: int
    summary: str
    steps: list[str]
    id: int | None = None
    effectiveness: int | None = None
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    created_by: str = "ai"


@dataclass
class HistoryEntry:
    action_type: str
    target: str
    status: str
    user_approved: bool
    id: int | None = None
    command_text: str | None = None
    output_stdout: str | None = None
    output_stderr: str | None = None
    error_message: str | None = None
    requested_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    executed_at: datetime | None = None
    duration_ms: int | None = None
