"""Process list table widget."""

from __future__ import annotations

from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem

from archguard.core.models.system import ProcessInfo


class ProcessTable(QTableWidget):
    HEADERS = ["PID", "Name", "User", "CPU %", "MEM %", "Status"]

    def __init__(self, parent=None) -> None:
        super().__init__(0, len(self.HEADERS), parent)
        self.setHorizontalHeaderLabels(self.HEADERS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setEditTriggers(QTableWidget.NoEditTriggers)

    def update_processes(self, processes: list[ProcessInfo]) -> None:
        self.setRowCount(len(processes))
        for row, proc in enumerate(processes):
            values = [
                str(proc.pid),
                proc.name,
                proc.username,
                f"{proc.cpu_percent:.1f}",
                f"{proc.memory_percent:.1f}",
                proc.status,
            ]
            for col, val in enumerate(values):
                self.setItem(row, col, QTableWidgetItem(val))

    def selected_pid(self) -> int | None:
        rows = self.selectionModel().selectedRows()
        if not rows:
            return None
        item = self.item(rows[0].row(), 0)
        return int(item.text()) if item else None
