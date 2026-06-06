"""Command validator — blocks dangerous operations."""

from __future__ import annotations

import logging

from archguard.core.interfaces.validator import ValidationResult
from archguard.core.models.actions import ActionRequest, ActionType
from archguard.core.safety.rules_engine import SafetyRules, load_safety_rules

logger = logging.getLogger(__name__)


class CommandValidator:
    def __init__(self, rules: SafetyRules | None = None, rules_path=None) -> None:
        if rules is not None:
            self._rules = rules
        elif rules_path is not None:
            self._rules = load_safety_rules(rules_path)
        else:
            from pathlib import Path

            self._rules = load_safety_rules(
                Path(__file__).resolve().parents[3] / "config" / "safety_rules.toml"
            )

    @property
    def rules(self) -> SafetyRules:
        return self._rules

    def validate(self, request: ActionRequest) -> ValidationResult:
        if not request.user_approved and self._rules.require_explicit_dialog:
            return ValidationResult(False, "User approval is required before execution")

        text = request.command_text.strip()
        if text:
            for pattern in self._rules.blocked_patterns:
                if pattern.search(text):
                    logger.warning("Blocked dangerous command pattern: %s", text)
                    return ValidationResult(False, f"Blocked dangerous command: {text}")

        return self._validate_action_type(request)

    def _validate_action_type(self, request: ActionRequest) -> ValidationResult:
        action = request.action_type
        target = request.target

        if action == ActionType.RESTART_SERVICE:
            if target not in self._rules.allowed_restart_services:
                return ValidationResult(
                    False,
                    f"Service '{target}' is not in the allowed restart list",
                )
            return ValidationResult(True)

        if action == ActionType.STOP_SERVICE:
            return ValidationResult(False, "Stopping services is disabled for safety")

        if action == ActionType.START_SERVICE:
            if target not in self._rules.allowed_restart_services:
                return ValidationResult(
                    False,
                    f"Service '{target}' is not in the allowed service list",
                )
            return ValidationResult(True)

        if action == ActionType.KILL_PROCESS:
            if not self._rules.kill_process_allowed:
                return ValidationResult(False, "Process termination is disabled")
            if not target.isdigit():
                return ValidationResult(False, "Process target must be a numeric PID")
            return ValidationResult(True)

        if action == ActionType.VIEW_LOGS:
            if not self._rules.view_logs_allowed:
                return ValidationResult(False, "Log viewing is disabled")
            return ValidationResult(True)

        if action == ActionType.MAINTENANCE:
            if target not in self._rules.allowed_maintenance:
                return ValidationResult(
                    False,
                    f"Maintenance action '{target}' is not allowed",
                )
            return ValidationResult(True)

        return ValidationResult(False, f"Unknown action type: {action}")
