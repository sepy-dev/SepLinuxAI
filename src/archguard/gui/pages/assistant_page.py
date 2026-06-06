"""AI assistant page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from archguard.core.models.analysis import AnalysisResult
from archguard.gui.app_controller import AppController
from archguard.gui.widgets.recommendation_card import RecommendationCard
from archguard.gui.workers.ai_worker import AIWorker


class AssistantPage(QWidget):
    def __init__(self, controller: AppController, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller
        self._worker: AIWorker | None = None

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>AI Assistant</h2>"))

        status = "available" if controller.ollama_available() else "unavailable"
        self._status = QLabel(f"Ollama: {status}")
        layout.addWidget(self._status)

        input_row = QHBoxLayout()
        self._query = QLineEdit()
        self._query.setPlaceholderText("Ask about system health, logs, or performance...")
        self._analyze_btn = QPushButton("Analyze System")
        self._analyze_btn.clicked.connect(self._start_analysis)
        input_row.addWidget(self._query)
        input_row.addWidget(self._analyze_btn)
        layout.addLayout(input_row)

        self._summary = QTextEdit()
        self._summary.setReadOnly(True)
        self._summary.setMaximumHeight(120)
        layout.addWidget(self._summary)

        self._rec_area = QScrollArea()
        self._rec_container = QWidget()
        self._rec_layout = QVBoxLayout(self._rec_container)
        self._rec_area.setWidget(self._rec_container)
        self._rec_area.setWidgetResizable(True)
        layout.addWidget(self._rec_area)

    def _start_analysis(self) -> None:
        query = self._query.text().strip() or None
        self._analyze_btn.setEnabled(False)
        self._summary.setPlainText("Analyzing system...")

        self._worker = AIWorker(self._controller, query)
        self._worker.analysis_ready.connect(self._on_result)
        self._worker.failed.connect(self._on_error)
        self._worker.finished.connect(lambda: self._analyze_btn.setEnabled(True))
        self._worker.start()

    def _on_result(self, result: AnalysisResult) -> None:
        text = result.summary
        if result.issues:
            text += "\n\nIssues:\n" + "\n".join(f"• {i}" for i in result.issues)
        self._summary.setPlainText(text)

        while self._rec_layout.count():
            item = self._rec_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for rec in result.recommendations:
            self._rec_layout.addWidget(RecommendationCard(rec))

        self._rec_layout.addStretch()

    def _on_error(self, message: str) -> None:
        self._summary.setPlainText(f"Error: {message}")
