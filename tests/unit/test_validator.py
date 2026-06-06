from archguard.core.models.actions import ActionRequest, ActionType
from archguard.core.safety.rules_engine import SafetyRules
from archguard.core.safety.validator import CommandValidator


def _validator() -> CommandValidator:
    rules = SafetyRules(
        blocked_patterns=(),
        allowed_restart_services=frozenset({"nginx"}),
        kill_process_allowed=True,
        view_logs_allowed=True,
        allowed_maintenance=frozenset(),
        require_explicit_dialog=True,
        log_all_attempts=True,
    )
    return CommandValidator(rules=rules)


def test_blocks_without_approval() -> None:
    v = _validator()
    req = ActionRequest(
        action_type=ActionType.VIEW_LOGS,
        target="system",
        user_approved=False,
    )
    result = v.validate(req)
    assert not result.allowed


def test_allows_approved_view_logs() -> None:
    v = _validator()
    req = ActionRequest(
        action_type=ActionType.VIEW_LOGS,
        target="system",
        user_approved=True,
    )
    result = v.validate(req)
    assert result.allowed


def test_blocks_unlisted_service_restart() -> None:
    v = _validator()
    req = ActionRequest(
        action_type=ActionType.RESTART_SERVICE,
        target="unknown.service",
        user_approved=True,
    )
    result = v.validate(req)
    assert not result.allowed


def test_blocks_dangerous_command_text() -> None:
    import re

    from archguard.core.safety.danger_patterns import DEFAULT_BLOCKED_PATTERNS

    rules = SafetyRules(
        blocked_patterns=tuple(re.compile(p, re.I) for p in DEFAULT_BLOCKED_PATTERNS),
        allowed_restart_services=frozenset({"nginx"}),
        kill_process_allowed=True,
        view_logs_allowed=True,
        allowed_maintenance=frozenset(),
        require_explicit_dialog=False,
        log_all_attempts=True,
    )
    v = CommandValidator(rules=rules)
    req = ActionRequest(
        action_type=ActionType.VIEW_LOGS,
        target="x",
        command_text="rm -rf /",
        user_approved=True,
    )
    result = v.validate(req)
    assert not result.allowed
