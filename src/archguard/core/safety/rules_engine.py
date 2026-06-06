"""Load and apply safety rules from configuration."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from archguard.core.safety.danger_patterns import DEFAULT_BLOCKED_PATTERNS


@dataclass(frozen=True)
class SafetyRules:
    blocked_patterns: tuple[re.Pattern[str], ...]
    allowed_restart_services: frozenset[str]
    kill_process_allowed: bool
    view_logs_allowed: bool
    allowed_maintenance: frozenset[str]
    require_explicit_dialog: bool
    log_all_attempts: bool


def load_safety_rules(path: Path) -> SafetyRules:
    patterns = list(DEFAULT_BLOCKED_PATTERNS)
    allowed_restart: list[str] = []
    kill_allowed = True
    view_logs = True
    maintenance: list[str] = []
    require_dialog = True
    log_attempts = True

    if path.exists():
        with path.open("rb") as f:
            raw = tomllib.load(f)
        patterns = raw.get("blocked_patterns", {}).get("patterns", patterns)
        allowed = raw.get("allowed_actions", {})
        allowed_restart = allowed.get("restart_service", [])
        kill_allowed = bool(allowed.get("kill_process", True))
        view_logs = bool(allowed.get("view_logs", True))
        maintenance = allowed.get("maintenance", [])
        approval = raw.get("approval", {})
        require_dialog = bool(approval.get("require_explicit_dialog", True))
        log_attempts = bool(approval.get("log_all_attempts", True))

    compiled = tuple(re.compile(p, re.IGNORECASE) for p in patterns)
    return SafetyRules(
        blocked_patterns=compiled,
        allowed_restart_services=frozenset(allowed_restart),
        kill_process_allowed=kill_allowed,
        view_logs_allowed=view_logs,
        allowed_maintenance=frozenset(maintenance),
        require_explicit_dialog=require_dialog,
        log_all_attempts=log_attempts,
    )
