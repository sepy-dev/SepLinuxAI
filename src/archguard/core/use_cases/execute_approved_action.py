"""Execute a user-approved action with audit logging."""

from __future__ import annotations

from archguard.core.executor.action_executor import ActionExecutor
from archguard.core.memory.memory_service import MemoryService
from archguard.core.models.actions import ActionRequest, ActionResult, ActionStatus
from archguard.core.models.memory import HistoryEntry


class ExecuteApprovedActionUseCase:
    def __init__(self, executor: ActionExecutor, memory: MemoryService) -> None:
        self._executor = executor
        self._memory = memory

    def execute(self, request: ActionRequest) -> ActionResult:
        if not request.user_approved:
            result = ActionResult(
                request=request,
                status=ActionStatus.REJECTED,
                error_message="User approval required",
            )
            self._log(result)
            return result

        result = self._executor.execute(request)
        self._log(result)
        return result

    def _log(self, result: ActionResult) -> None:
        self._memory.record_action(
            HistoryEntry(
                action_type=result.request.action_type.value,
                target=result.request.target,
                command_text=result.request.command_text or None,
                status=result.status.value,
                user_approved=result.request.user_approved,
                output_stdout=result.stdout or None,
                output_stderr=result.stderr or None,
                error_message=result.error_message or None,
                requested_at=result.requested_at,
                executed_at=result.executed_at,
                duration_ms=result.duration_ms,
            )
        )
