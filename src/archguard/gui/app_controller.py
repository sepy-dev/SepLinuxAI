"""Bridge between GUI and application use cases."""

from __future__ import annotations

import logging

from PySide6.QtCore import QObject, Signal

from archguard.app import ApplicationContext
from archguard.core.models.actions import ActionRequest, ActionResult
from archguard.core.models.analysis import AnalysisResult
from archguard.core.models.memory import HistoryEntry
from archguard.core.models.system import SystemSnapshot

logger = logging.getLogger(__name__)


class AppController(QObject):
    snapshot_updated = Signal(object)
    analysis_completed = Signal(object)
    action_completed = Signal(object)
    error_occurred = Signal(str)

    def __init__(self, context: ApplicationContext) -> None:
        super().__init__()
        self._ctx = context

    @property
    def settings(self):
        return self._ctx.settings

    def collect_snapshot(self, log_lines: int | None = None) -> SystemSnapshot:
        lines = log_lines or self._ctx.settings.log_lines_default
        return self._ctx.monitor.execute(log_lines=lines)

    def run_analysis(self, query: str | None = None) -> AnalysisResult:
        return self._ctx.analyze.execute(user_query=query)

    def execute_action(self, request: ActionRequest) -> ActionResult:
        return self._ctx.execute_action.execute(request)

    def validate_action(self, request: ActionRequest) -> tuple[bool, str]:
        result = self._ctx.executor.validate_only(request)
        return result.allowed, result.reason

    def get_history(self, limit: int = 50) -> list[HistoryEntry]:
        return self._ctx.action_history.execute(limit)

    def ollama_available(self) -> bool:
        return self._ctx.ollama.is_available()
