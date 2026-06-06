"""System overview dashboard page."""

from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from archguard.core.models.actions import ActionRequest, ActionType
from archguard.core.models.system import SystemSnapshot
from archguard.gui.app_controller import AppController
from archguard.gui.widgets.approval_dialog import ApprovalDialog
from archguard.gui.widgets.metric_card import MetricCard
from archguard.gui.widgets.process_table import ProcessTable
from archguard.utils.formatters import format_bytes, format_percent


class OverviewPage(QWidget):
    def __init__(self, controller: AppController | None = None, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("<h2>System Overview</h2>"))

        grid = QGridLayout()
        self._cpu = MetricCard("CPU Usage")
        self._memory = MetricCard("Memory")
        self._disk = MetricCard("Primary Disk")
        self._network = MetricCard("Network")
        grid.addWidget(self._cpu, 0, 0)
        grid.addWidget(self._memory, 0, 1)
        grid.addWidget(self._disk, 1, 0)
        grid.addWidget(self._network, 1, 1)
        layout.addLayout(grid)

        proc_header = QHBoxLayout()
        proc_header.addWidget(QLabel("<b>Top Processes</b>"))
        self._kill_btn = QPushButton("Kill Selected")
        self._kill_btn.setObjectName("dangerButton")
        self._kill_btn.clicked.connect(self._kill_selected)
        proc_header.addStretch()
        proc_header.addWidget(self._kill_btn)
        layout.addLayout(proc_header)

        self._processes = ProcessTable()
        layout.addWidget(self._processes)

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        if snapshot.cpu:
            self._cpu.set_value(format_percent(snapshot.cpu.percent), snapshot.cpu.percent)
        if snapshot.memory:
            self._memory.set_value(
                f"{format_bytes(snapshot.memory.used_bytes)} / "
                f"{format_bytes(snapshot.memory.total_bytes)}",
                snapshot.memory.percent,
            )
        if snapshot.disks:
            d = snapshot.disks[0]
            self._disk.set_value(
                f"{d.mountpoint}: {format_bytes(d.used_bytes)} / {format_bytes(d.total_bytes)}",
                d.percent,
            )
        if snapshot.network:
            n = snapshot.network
            self._network.set_value(
                f"↑ {format_bytes(n.bytes_sent)}  ↓ {format_bytes(n.bytes_recv)}"
            )
        self._processes.update_processes(snapshot.processes)

    def _kill_selected(self) -> None:
        if not self._controller:
            return
        pid = self._processes.selected_pid()
        if pid is None:
            QMessageBox.warning(self, "No selection", "Select a process first.")
            return

        request = ActionRequest(
            action_type=ActionType.KILL_PROCESS,
            target=str(pid),
            command_text=f"kill {pid}",
        )
        allowed, reason = self._controller.validate_action(request)
        if not allowed:
            QMessageBox.critical(self, "Blocked", reason)
            return

        dialog = ApprovalDialog(request, reason, self)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return

        approved = ActionRequest(
            action_type=request.action_type,
            target=request.target,
            command_text=request.command_text,
            user_approved=True,
        )
        result = self._controller.execute_action(approved)
        if result.status.value == "success":
            QMessageBox.information(self, "Success", result.stdout)
        else:
            QMessageBox.critical(
                self,
                "Failed",
                result.error_message or result.stderr or "Kill failed",
            )
