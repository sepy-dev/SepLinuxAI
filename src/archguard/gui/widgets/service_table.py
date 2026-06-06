"""Systemd service table widget."""

from __future__ import annotations

from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem

from archguard.core.models.system import ServiceInfo


class ServiceTable(QTableWidget):
    HEADERS = ["Unit", "Active", "Sub", "Load", "Enabled", "Description"]

    def __init__(self, parent=None) -> None:
        super().__init__(0, len(self.HEADERS), parent)
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setEditTriggers(QTableWidget.NoEditTriggers)

    def update_services(self, services: list[ServiceInfo]) -> None:
        self.setRowCount(len(services))
        for row, svc in enumerate(services):
            values = [
                svc.name,
                svc.active_state,
                svc.sub_state,
                svc.load_state,
                "yes" if svc.enabled else "no",
                svc.description[:80],
            ]
            for col, val in enumerate(values):
                self.setItem(row, col, QTableWidgetItem(val))

    def selected_service(self) -> str | None:
        rows = self.selectionModel().selectedRows()
        if not rows:
            return None
        item = self.item(rows[0].row(), 0)
        return item.text() if item else None
