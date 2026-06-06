"""Build prompts for system analysis."""

from __future__ import annotations

import json

from archguard.core.models.memory import IssueRecord, SolutionRecord
from archguard.core.models.system import SystemSnapshot
from archguard.utils.formatters import format_bytes, format_percent


class PromptBuilder:
    SYSTEM_PROMPT = """You are ArchGuard AI, a Linux system administration assistant.
Analyze system metrics and logs. Explain issues in simple language.
Never suggest executing dangerous commands (rm -rf, mkfs, dd, shutdown, reboot).
Respond in this JSON format:
{
  "summary": "brief overview",
  "issues": ["issue 1", "issue 2"],
  "recommendations": [
    {
      "title": "short title",
      "explanation": "plain language explanation",
      "proposed_action": "what to do",
      "risk_level": "low|medium|high",
      "severity": "info|warning|critical"
    }
  ]
}
Return ONLY valid JSON, no markdown fences."""

    def build_analysis_prompt(
        self,
        snapshot: SystemSnapshot,
        user_query: str | None = None,
        recent_issues: list[IssueRecord] | None = None,
        recent_solutions: list[SolutionRecord] | None = None,
    ) -> str:
        metrics = self._format_metrics(snapshot)
        history = self._format_history(recent_issues or [], recent_solutions or [])
        query = user_query or "Analyze the current system state and detect possible problems."

        return f"""User question: {query}

## System Metrics
{metrics}

## Recent Log Excerpt (warnings and above)
{snapshot.log_excerpt[:4000]}

## Previous Issues and Solutions
{history}

Provide your analysis as JSON."""

    def _format_metrics(self, snapshot: SystemSnapshot) -> str:
        lines: list[str] = []
        if snapshot.cpu:
            c = snapshot.cpu
            lines.append(
                f"CPU: {format_percent(c.percent)} "
                f"(cores={c.core_count}, load={c.load_avg})"
            )
        if snapshot.memory:
            m = snapshot.memory
            lines.append(
                f"Memory: {format_percent(m.percent)} "
                f"({format_bytes(m.used_bytes)}/{format_bytes(m.total_bytes)})"
            )
        if snapshot.disks:
            for d in snapshot.disks[:5]:
                lines.append(
                    f"Disk {d.mountpoint}: {format_percent(d.percent)} "
                    f"({format_bytes(d.used_bytes)}/{format_bytes(d.total_bytes)})"
                )
        if snapshot.network:
            n = snapshot.network
            lines.append(
                f"Network: sent={format_bytes(n.bytes_sent)} "
                f"recv={format_bytes(n.bytes_recv)} "
                f"errors in/out={n.errin}/{n.errout}"
            )
        if snapshot.processes:
            lines.append("Top processes:")
            for p in snapshot.processes[:5]:
                lines.append(
                    f"  PID {p.pid} {p.name}: CPU {p.cpu_percent:.1f}% "
                    f"MEM {p.memory_percent:.1f}%"
                )
        failed_services = [
            s for s in snapshot.services if s.active_state in ("failed", "inactive")
        ]
        if failed_services:
            lines.append("Notable services:")
            for s in failed_services[:10]:
                lines.append(f"  {s.name}: {s.active_state} ({s.sub_state})")
        return "\n".join(lines) or "No metrics available"

    def _format_history(
        self,
        issues: list[IssueRecord],
        solutions: list[SolutionRecord],
    ) -> str:
        if not issues and not solutions:
            return "No prior history."
        parts: list[str] = []
        for issue in issues[:5]:
            parts.append(f"- Issue: {issue.title} ({issue.severity}): {issue.description}")
        for sol in solutions[:5]:
            parts.append(f"- Solution: {sol.summary}: {json.dumps(sol.steps)}")
        return "\n".join(parts)
