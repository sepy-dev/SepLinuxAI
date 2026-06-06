"""System logs page."""

from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QSpinBox, QVBoxLayout, QWidget

from archguard.gui.app_controller import AppController
from archguard.gui.widgets.log_viewer import LogViewer
from archguard.gui.workers.ai_worker import AIWorker


class LogsPage(QWidget):
    def __init__(self, controller: AppController, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>System Logs</h2>"))

        controls = QHBoxLayout()
        self._lines = QSpinBox()
        self._lines.setRange(50, 2000)
        self._lines.setValue(controller.settings.log_lines_default)
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        analyze_btn = QPushButton("Analyze with AI")
        analyze_btn.clicked.connect(self._analyze_logs)
        controls.addWidget(QLabel("Lines:"))
        controls.addWidget(self._lines)
        controls.addWidget(refresh_btn)
        controls.addWidget(analyze_btn)
        controls.addStretch()
        layout.addLayout(controls)

        self._viewer = LogViewer()
        layout.addWidget(self._viewer)

    def refresh(self) -> None:
        snapshot = self._controller.collect_snapshot(log_lines=self._lines.value())
        self._viewer.set_logs(snapshot.log_excerpt)

    def _analyze_logs(self) -> None:
        query = "Analyze these system logs and explain any problems in simple language."
        worker = AIWorker(self._controller, query)
        worker.analysis_ready.connect(
            lambda r: self._viewer.appendPlainText(
                f"\n\n--- AI Analysis ---\n{r.summary}"
            )
        )
        worker.start()
