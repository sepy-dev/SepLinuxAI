"""AI analysis module — orchestrates prompt, LLM, and parsing."""

from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict

from archguard.core.ai.prompt_builder import PromptBuilder
from archguard.core.ai.response_parser import ResponseParser
from archguard.core.memory.memory_service import MemoryService
from archguard.core.models.analysis import AnalysisResult
from archguard.core.models.memory import IssueRecord
from archguard.core.models.system import SystemSnapshot
from archguard.infrastructure.ollama.client import OllamaClient

logger = logging.getLogger(__name__)


class AIAnalyzer:
    def __init__(
        self,
        llm_client: OllamaClient,
        memory: MemoryService,
        prompt_builder: PromptBuilder | None = None,
        response_parser: ResponseParser | None = None,
    ) -> None:
        self._llm = llm_client
        self._memory = memory
        self._prompts = prompt_builder or PromptBuilder()
        self._parser = response_parser or ResponseParser()

    def analyze(
        self,
        snapshot: SystemSnapshot,
        user_query: str | None = None,
    ) -> AnalysisResult:
        if not self._llm.is_available():
            return AnalysisResult(
                summary="Ollama is not available. Start Ollama and pull a model.",
                issues=["Ollama service unreachable"],
                raw_response="",
                model_name=self._llm.model_name,
            )

        recent_issues = self._memory.get_recent_issues(5)
        recent_solutions = []
        for issue in recent_issues:
            if issue.id:
                recent_solutions.extend(
                    self._memory.get_solutions_for_issue(issue.id)[:2]
                )

        prompt = self._prompts.build_analysis_prompt(
            snapshot, user_query, recent_issues, recent_solutions
        )

        start = time.perf_counter()
        try:
            raw = self._llm.generate(prompt, system=self._prompts.SYSTEM_PROMPT)
        except RuntimeError as exc:
            logger.error("AI analysis failed: %s", exc)
            return AnalysisResult(
                summary=str(exc),
                issues=["AI analysis failed"],
                raw_response="",
                model_name=self._llm.model_name,
            )
        duration_ms = int((time.perf_counter() - start) * 1000)

        result = self._parser.parse(raw, self._llm.model_name, duration_ms)
        self._persist_result(snapshot, user_query, result)
        return result

    def _persist_result(
        self,
        snapshot: SystemSnapshot,
        user_query: str | None,
        result: AnalysisResult,
    ) -> None:
        metrics_json = json.dumps(
            {
                "cpu_percent": snapshot.cpu.percent if snapshot.cpu else None,
                "memory_percent": snapshot.memory.percent if snapshot.memory else None,
                "disk_count": len(snapshot.disks),
                "process_count": len(snapshot.processes),
                "service_count": len(snapshot.services),
            }
        )
        self._memory.save_analysis_session(
            user_query=user_query,
            model_name=result.model_name,
            metrics_json=metrics_json,
            logs_excerpt=snapshot.log_excerpt[:2000],
            raw_response=result.raw_response,
            parsed_json=json.dumps(
                {
                    "summary": result.summary,
                    "issues": result.issues,
                    "recommendations": [asdict(r) for r in result.recommendations],
                },
                default=str,
            ),
            duration_ms=result.duration_ms,
        )

        for issue_text in result.issues:
            issue_id = self._memory.save_issue(
                IssueRecord(
                    title=issue_text[:120],
                    description=issue_text,
                    severity="warning",
                    category="ai",
                    source="ai",
                )
            )
            for rec in result.recommendations:
                self._memory.save_recommendation(rec, result.model_name, issue_id)
