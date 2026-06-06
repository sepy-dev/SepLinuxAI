"""AI analysis result models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class Recommendation:
    title: str
    explanation: str
    proposed_action: str = ""
    action_payload: dict[str, str] = field(default_factory=dict)
    risk_level: RiskLevel = RiskLevel.LOW
    severity: Severity = Severity.INFO


@dataclass
class AnalysisResult:
    summary: str
    issues: list[str] = field(default_factory=list)
    recommendations: list[Recommendation] = field(default_factory=list)
    raw_response: str = ""
    model_name: str = ""
    duration_ms: int = 0
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
