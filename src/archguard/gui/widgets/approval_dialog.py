"""Mandatory approval dialog before executing actions."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QTextEdit,
    QVBoxLayout,
)

from archguard.core.models.actions import ActionRequest


class ApprovalDialog(QDialog):
    def __init__(self, request: ActionRequest, reason: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Confirm Action")
        self.setMinimumWidth(480)
        self._approved = False

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<b>Review this action before proceeding</b>"))

        details = (
            f"Type: {request.action_type.value}\n"
            f"Target: {request.target}\n"
            f"Command: {request.command_text or '(none)'}"
        )
        if reason:
            details += f"\nValidation: {reason}"

        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(details)
        layout.addWidget(text)

        buttons = QDialogButtonBox()
        approve = buttons.addButton("Approve", QDialogButtonBox.AcceptRole)
        approve.setObjectName("dangerButton")
        buttons.addButton("Cancel", QDialogButtonBox.RejectRole)
        buttons.accepted.connect(self._on_approve)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_approve(self) -> None:
        self._approved = True
        self.accept()

    @property
    def approved(self) -> bool:
        return self._approved
