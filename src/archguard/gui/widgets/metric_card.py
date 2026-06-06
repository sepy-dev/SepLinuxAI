"""Metric display card widget."""

from __future__ import annotations

from PySide6.QtWidgets import QFrame, QLabel, QProgressBar, QVBoxLayout


class MetricCard(QFrame):
    def __init__(self, title: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("metricCard")
        layout = QVBoxLayout(self)

        self._title = QLabel(title)
        self._title.setObjectName("metricTitle")
        self._value = QLabel("—")
        self._value.setObjectName("metricValue")
        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setVisible(False)

        layout.addWidget(self._title)
        layout.addWidget(self._value)
        layout.addWidget(self._bar)

    def set_value(self, text: str, percent: float | None = None) -> None:
        self._value.setText(text)
        if percent is not None:
            self._bar.setVisible(True)
            self._bar.setValue(int(min(100, max(0, percent))))
        else:
            self._bar.setVisible(False)
