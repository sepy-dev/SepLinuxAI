"""Action request and result models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class ActionType(str, Enum):
    RESTART_SERVICE = "restart_service"
    STOP_SERVICE = "stop_service"
    START_SERVICE = "start_service"
    KILL_PROCESS = "kill_process"
    VIEW_LOGS = "view_logs"
    MAINTENANCE = "maintenance"


class ActionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass(frozen=True)
class ActionRequest:
    action_type: ActionType
    target: str
    command_text: str = ""
    payload: dict[str, str] = field(default_factory=dict)
    user_approved: bool = False


@dataclass
class ActionResult:
    request: ActionRequest
    status: ActionStatus
    stdout: str = ""
    stderr: str = ""
    error_message: str = ""
    requested_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    executed_at: datetime | None = None
    duration_ms: int | None = None
