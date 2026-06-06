"""Settings page."""

from __future__ import annotations

from PySide6.QtWidgets import QFormLayout, QLabel, QVBoxLayout, QWidget

from archguard.gui.app_controller import AppController
from archguard.utils.arch_checks import check_environment, ollama_model_list


class SettingsPage(QWidget):
    def __init__(self, controller: AppController, parent=None) -> None:
        super().__init__(parent)
        self._controller = controller
        settings = controller.settings

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>Settings</h2>"))

        form = QFormLayout()
        form.addRow("Application", QLabel(settings.name))
        form.addRow("Version", QLabel(settings.version))
        form.addRow("Ollama Host", QLabel(settings.ollama.host))
        form.addRow("Ollama Model", QLabel(settings.ollama.model))
        form.addRow("Database", QLabel(str(settings.database.path)))
        form.addRow("Poll Interval", QLabel(f"{settings.poll_interval_seconds}s"))
        layout.addLayout(form)

        env = check_environment()
        layout.addWidget(QLabel("<b>Environment</b>"))
        env_text = (
            f"systemd: {'yes' if env.systemd_available else 'no'}\n"
            f"journalctl: {'yes' if env.journalctl_available else 'no'}\n"
            f"ollama: {'yes' if env.ollama_available else 'no'}\n"
            f"display: {'yes' if env.display_available else 'no'}"
        )
        layout.addWidget(QLabel(env_text))

        models = ollama_model_list()
        if models:
            layout.addWidget(QLabel("<b>Installed Ollama Models</b>"))
            layout.addWidget(QLabel(", ".join(models)))

        if env.warnings:
            layout.addWidget(QLabel("<b>Warnings</b>"))
            layout.addWidget(QLabel("\n".join(env.warnings)))

        layout.addStretch()
