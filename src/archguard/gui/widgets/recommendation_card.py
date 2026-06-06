"""AI recommendation display card."""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from archguard.core.models.analysis import Recommendation


class RecommendationCard(QFrame):
    def __init__(self, recommendation: Recommendation, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("metricCard")
        layout = QVBoxLayout(self)

        title = QLabel(f"<b>{recommendation.title}</b>")
        meta = QLabel(
            f"Risk: {recommendation.risk_level.value} | "
            f"Severity: {recommendation.severity.value}"
        )
        meta.setObjectName("metricTitle")
        body = QLabel(recommendation.explanation)
        body.setWordWrap(True)
        action = QLabel(f"Suggested: {recommendation.proposed_action}")
        action.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(meta)
        layout.addWidget(body)
        if recommendation.proposed_action:
            layout.addWidget(action)
