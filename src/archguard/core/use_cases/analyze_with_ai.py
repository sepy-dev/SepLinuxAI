"""Run AI analysis on current system state."""

from __future__ import annotations

from archguard.core.ai.analyzer import AIAnalyzer
from archguard.core.collector.snapshot_builder import SnapshotBuilder
from archguard.core.models.analysis import AnalysisResult


class AnalyzeWithAIUseCase:
    def __init__(
        self,
        snapshot_builder: SnapshotBuilder,
        analyzer: AIAnalyzer,
    ) -> None:
        self._builder = snapshot_builder
        self._analyzer = analyzer

    def execute(
        self,
        user_query: str | None = None,
        log_lines: int = 200,
    ) -> AnalysisResult:
        snapshot = self._builder.build(log_lines=log_lines)
        return self._analyzer.analyze(snapshot, user_query=user_query)
