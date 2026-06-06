"""Background worker for Ollama AI analysis."""

from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from archguard.gui.app_controller import AppController


class AIWorker(QThread):
    analysis_ready = Signal(object)
    failed = Signal(str)

    def __init__(self, controller: AppController, query: str | None = None) -> None:
        super().__init__()
        self._controller = controller
        self._query = query

    def run(self) -> None:
        try:
            result = self._controller.run_analysis(self._query)
            self.analysis_ready.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))
