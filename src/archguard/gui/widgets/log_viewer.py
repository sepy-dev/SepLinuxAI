"""Read-only log viewer widget."""

from __future__ import annotations

from PySide6.QtWidgets import QPlainTextEdit


class LogViewer(QPlainTextEdit):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.NoWrap)

    def set_logs(self, text: str) -> None:
        self.setPlainText(text)
