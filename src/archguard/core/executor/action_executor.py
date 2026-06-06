"""Executes validated, user-approved actions."""

from __future__ import annotations

import logging
import subprocess
import time
from datetime import datetime, timezone

import psutil

from archguard.core.interfaces.validator import ValidationResult
from archguard.core.models.actions import ActionRequest, ActionResult, ActionStatus, ActionType
from archguard.core.safety.validator import CommandValidator
from archguard.infrastructure.system.journal_adapter import JournalAdapter
from archguard.infrastructure.system.systemd_adapter import SystemdAdapter

logger = logging.getLogger(__name__)


class ActionExecutor:
    def __init__(
        self,
        validator: CommandValidator,
        systemd: SystemdAdapter,
        journal: JournalAdapter,
    ) -> None:
        self._validator = validator
        self._systemd = systemd
        self._journal = journal

    def execute(self, request: ActionRequest) -> ActionResult:
        requested_at = datetime.now(timezone.utc)
        validation = self._validator.validate(request)

        if not validation.allowed:
            return ActionResult(
                request=request,
                status=ActionStatus.REJECTED,
                error_message=validation.reason,
                requested_at=requested_at,
            )

        start = time.perf_counter()
        try:
            stdout, stderr, status = self._dispatch(request)
        except Exception as exc:
            logger.exception("Action execution failed")
            return ActionResult(
                request=request,
                status=ActionStatus.FAILED,
                error_message=str(exc),
                requested_at=requested_at,
                executed_at=datetime.now(timezone.utc),
                duration_ms=int((time.perf_counter() - start) * 1000),
            )

        duration_ms = int((time.perf_counter() - start) * 1000)
        return ActionResult(
            request=request,
            status=status,
            stdout=stdout,
            stderr=stderr,
            requested_at=requested_at,
            executed_at=datetime.now(timezone.utc),
            duration_ms=duration_ms,
        )

    def validate_only(self, request: ActionRequest) -> ValidationResult:
        return self._validator.validate(request)

    def _dispatch(
        self, request: ActionRequest
    ) -> tuple[str, str, ActionStatus]:
        action = request.action_type
        target = request.target

        if action == ActionType.RESTART_SERVICE:
            ok, out, err = self._systemd.restart_service(target)
            return out, err, ActionStatus.SUCCESS if ok else ActionStatus.FAILED

        if action == ActionType.START_SERVICE:
            ok, out, err = self._systemd.start_service(target)
            return out, err, ActionStatus.SUCCESS if ok else ActionStatus.FAILED

        if action == ActionType.STOP_SERVICE:
            ok, out, err = self._systemd.stop_service(target)
            return out, err, ActionStatus.SUCCESS if ok else ActionStatus.FAILED

        if action == ActionType.KILL_PROCESS:
            return self._kill_process(int(target))

        if action == ActionType.VIEW_LOGS:
            unit = request.payload.get("unit")
            lines = int(request.payload.get("lines", "200"))
            logs = self._journal.collect_logs(lines=lines, unit=unit)
            return logs, "", ActionStatus.SUCCESS

        if action == ActionType.MAINTENANCE and target == "clear_package_cache":
            return self._clear_package_cache()

        return "", "", ActionStatus.FAILED

    def _kill_process(self, pid: int) -> tuple[str, str, ActionStatus]:
        try:
            proc = psutil.Process(pid)
            name = proc.name()
            proc.terminate()
            proc.wait(timeout=5)
            return f"Terminated process {pid} ({name})", "", ActionStatus.SUCCESS
        except psutil.TimeoutExpired:
            proc.kill()
            return f"Killed process {pid}", "", ActionStatus.SUCCESS
        except psutil.NoSuchProcess:
            return "", f"Process {pid} not found", ActionStatus.FAILED
        except psutil.AccessDenied:
            return "", f"Permission denied for PID {pid}", ActionStatus.FAILED

    def _clear_package_cache(self) -> tuple[str, str, ActionStatus]:
        result = subprocess.run(
            ["pacman", "-Sc", "--noconfirm"],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        status = ActionStatus.SUCCESS if result.returncode == 0 else ActionStatus.FAILED
        return result.stdout, result.stderr, status
