"""Main application window."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from archguard.gui.app_controller import AppController
from archguard.gui.pages.assistant_page import AssistantPage
from archguard.gui.pages.history_page import HistoryPage
from archguard.gui.pages.logs_page import LogsPage
from archguard.gui.pages.overview_page import OverviewPage
from archguard.gui.pages.services_page import ServicesPage
from archguard.gui.pages.settings_page import SettingsPage
from archguard.gui.widgets.sidebar import Sidebar
from archguard.gui.workers.metrics_worker import MetricsWorker
from archguard.infrastructure.config.settings_loader import AppSettings


class MainWindow(QMainWindow):
    def __init__(self, controller: AppController, settings: AppSettings) -> None:
        super().__init__()
        self._controller = controller
        self.setWindowTitle(settings.name)
        self.resize(settings.gui.window_width, settings.gui.window_height)

        self._load_theme(settings)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)

        self._sidebar = Sidebar()
        self._sidebar.page_selected.connect(self._show_page)
        root.addWidget(self._sidebar)

        content = QWidget()
        content.setObjectName("contentArea")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(16, 16, 16, 16)

        self._stack = QStackedWidget()
        self._pages = {
            "overview": OverviewPage(controller),
            "assistant": AssistantPage(controller),
            "logs": LogsPage(controller),
            "services": ServicesPage(controller),
            "history": HistoryPage(controller),
            "settings": SettingsPage(controller),
        }
        for page in self._pages.values():
            self._stack.addWidget(page)
        content_layout.addWidget(self._stack)
        root.addWidget(content, stretch=1)

        self._worker = MetricsWorker(controller, settings.poll_interval_seconds)
        self._worker.snapshot_ready.connect(self._on_snapshot)
        self._worker.failed.connect(self._on_worker_error)
        self._worker.start()

        self._show_page("overview")

    def _load_theme(self, settings: AppSettings) -> None:
        if settings.gui.theme == "dark":
            qss_path = settings.project_root / "assets" / "styles" / "dark_theme.qss"
            if qss_path.exists():
                self.setStyleSheet(Path(qss_path).read_text(encoding="utf-8"))

    def _show_page(self, key: str) -> None:
        page = self._pages.get(key)
        if page is None:
            return
        self._stack.setCurrentWidget(page)
        if hasattr(page, "refresh"):
            page.refresh()

    def _on_snapshot(self, snapshot) -> None:
        overview = self._pages["overview"]
        if isinstance(overview, OverviewPage):
            overview.update_snapshot(snapshot)

    def _on_worker_error(self, message: str) -> None:
        QMessageBox.warning(self, "Monitoring Error", message)

    def closeEvent(self, event) -> None:
        self._worker.stop()
        super().closeEvent(event)
