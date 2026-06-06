"""Sidebar navigation widget."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget

NAV_ITEMS = [
    ("overview", "Overview"),
    ("assistant", "AI Assistant"),
    ("logs", "Logs"),
    ("services", "Services"),
    ("history", "History"),
    ("settings", "Settings"),
]


class Sidebar(QWidget):
    page_selected = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self._buttons: dict[str, QPushButton] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        from PySide6.QtWidgets import QLabel

        title = QLabel("ArchGuard AI")
        title.setObjectName("sidebarTitle")
        layout.addWidget(title)

        for key, label in NAV_ITEMS:
            btn = QPushButton(label)
            btn.setObjectName("navButton")
            btn.setProperty("active", False)
            btn.clicked.connect(lambda checked=False, k=key: self._select(k))
            layout.addWidget(btn)
            self._buttons[key] = btn

        layout.addStretch()
        self._select("overview")

    def _select(self, key: str) -> None:
        for k, btn in self._buttons.items():
            btn.setProperty("active", k == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.page_selected.emit(key)
