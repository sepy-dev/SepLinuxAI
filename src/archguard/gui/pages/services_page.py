"""Systemd services management page."""

from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget

from archguard.core.models.actions import ActionRequest, ActionType
from archguard.gui.app_controller import AppController
from archguard.gui.widgets.approval_dialog import ApprovalDialog
from archguard.gui.widgets.service_table import ServiceTable


class ServicesPage(QWidget):
    def __init__(self, controller: AppController, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>Services</h2>"))

        controls = QHBoxLayout()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh)
        restart_btn = QPushButton("Restart Selected")
        restart_btn.setObjectName("dangerButton")
        restart_btn.clicked.connect(self._restart_selected)
        controls.addWidget(refresh_btn)
        controls.addWidget(restart_btn)
        controls.addStretch()
        layout.addLayout(controls)

        self._table = ServiceTable()
        layout.addWidget(self._table)

    def refresh(self) -> None:
        snapshot = self._controller.collect_snapshot(log_lines=10)
        self._table.update_services(snapshot.services)

    def _restart_selected(self) -> None:
        unit = self._table.selected_service()
        if not unit:
            QMessageBox.warning(self, "No selection", "Select a service first.")
            return

        request = ActionRequest(
            action_type=ActionType.RESTART_SERVICE,
            target=unit,
            command_text=f"systemctl restart {unit}",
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
            QMessageBox.information(self, "Success", result.stdout or "Service restarted.")
            self.refresh()
        else:
            QMessageBox.critical(
                self,
                "Failed",
                result.error_message or result.stderr or "Action failed",
            )
