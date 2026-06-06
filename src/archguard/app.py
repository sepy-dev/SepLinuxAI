"""Application bootstrap and dependency wiring."""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from pathlib import Path

from archguard.core.ai.analyzer import AIAnalyzer
from archguard.core.collector.snapshot_builder import SnapshotBuilder
from archguard.core.executor.action_executor import ActionExecutor
from archguard.core.memory.memory_service import MemoryService
from archguard.core.safety.rules_engine import load_safety_rules
from archguard.core.safety.validator import CommandValidator
from archguard.core.use_cases.analyze_with_ai import AnalyzeWithAIUseCase
from archguard.core.use_cases.execute_approved_action import ExecuteApprovedActionUseCase
from archguard.core.use_cases.get_action_history import GetActionHistoryUseCase
from archguard.core.use_cases.monitor_system import MonitorSystemUseCase
from archguard.infrastructure.config.settings_loader import AppSettings, load_settings
from archguard.infrastructure.ollama.client import OllamaClient
from archguard.infrastructure.persistence.database import Database
from archguard.infrastructure.persistence.sqlite_repository import SQLiteRepository
from archguard.infrastructure.system.journal_adapter import JournalAdapter
from archguard.infrastructure.system.psutil_adapter import PsutilAdapter
from archguard.infrastructure.system.systemd_adapter import SystemdAdapter
from archguard.utils.arch_checks import check_environment
from archguard.utils.logging_setup import setup_logging

logger = logging.getLogger(__name__)


@dataclass
class ApplicationContext:
    settings: AppSettings
    monitor: MonitorSystemUseCase
    analyze: AnalyzeWithAIUseCase
    execute_action: ExecuteApprovedActionUseCase
    action_history: GetActionHistoryUseCase
    memory: MemoryService
    executor: ActionExecutor
    ollama: OllamaClient
    database: Database


def create_context(project_root: Path | None = None) -> ApplicationContext:
    settings = load_settings(project_root)
    setup_logging(
        settings.project_root / "config" / "logging.toml",
        settings.logging.file,
    )

    env = check_environment()
    for warning in env.warnings:
        logger.warning(warning)

    database = Database(settings.database.path)
    repository = SQLiteRepository(database)
    memory = MemoryService(repository)

    psutil_adapter = PsutilAdapter()
    systemd_adapter = SystemdAdapter()
    journal_adapter = JournalAdapter()

    snapshot_builder = SnapshotBuilder(
        psutil_adapter,
        systemd_adapter,
        journal_adapter,
        top_processes=settings.monitoring.top_processes,
    )

    safety_rules = load_safety_rules(settings.safety_rules_path)
    validator = CommandValidator(rules=safety_rules)
    executor = ActionExecutor(validator, systemd_adapter, journal_adapter)

    ollama = OllamaClient(settings.ollama)
    analyzer = AIAnalyzer(ollama, memory)

    return ApplicationContext(
        settings=settings,
        monitor=MonitorSystemUseCase(snapshot_builder),
        analyze=AnalyzeWithAIUseCase(snapshot_builder, analyzer),
        execute_action=ExecuteApprovedActionUseCase(executor, memory),
        action_history=GetActionHistoryUseCase(memory),
        memory=memory,
        executor=executor,
        ollama=ollama,
        database=database,
    )


def main() -> int:
    try:
        ctx = create_context()
    except Exception as exc:
        print(f"Failed to start ArchGuard: {exc}", file=sys.stderr)
        return 1

    from PySide6.QtWidgets import QApplication

    from archguard.gui.app_controller import AppController
    from archguard.gui.main_window import MainWindow

    app = QApplication(sys.argv)
    app.setApplicationName(ctx.settings.name)
    app.setApplicationVersion(ctx.settings.version)

    controller = AppController(ctx)
    window = MainWindow(controller, ctx.settings)
    window.show()

    exit_code = app.exec()
    ctx.ollama.close()
    ctx.database.close()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
