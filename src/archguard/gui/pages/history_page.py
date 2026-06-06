"""Action history page."""

from __future__ import annotations

from PySide6.QtWidgets import QHeaderView, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget

from archguard.gui.app_controller import AppController


class HistoryPage(QWidget):
    HEADERS = ["Time", "Type", "Target", "Status", "Approved"]

    def __init__(self, controller: AppController, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>Action History</h2>"))

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

        self._table = QTableWidget(0, len(self.HEADERS))
        self._table.setHorizontalHeaderLabels(self.HEADERS)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self._table)

    def refresh(self) -> None:
        entries = self._controller.get_history()
        self._table.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            values = [
                entry.requested_at.strftime("%Y-%m-%d %H:%M:%S"),
                entry.action_type,
                entry.target,
                entry.status,
                "yes" if entry.user_approved else "no",
            ]
            for col, val in enumerate(values):
                self._table.setItem(row, col, QTableWidgetItem(val))
