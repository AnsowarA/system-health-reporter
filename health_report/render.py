"""
health_report/render.py

Turn a Report into Markdown a technician could paste straight into a
ticket.
"""

from __future__ import annotations

from health_report.models import Report, Severity

_ICONS = {Severity.OK: "\u2705", Severity.WARNING: "\u26a0\ufe0f", Severity.CRITICAL: "\U0001f6a8"}


def render_markdown(report: Report) -> str:
    s = report.snapshot
    lines = [
        f"# System Health Report — {s.hostname}",
        (
            f"Collected {s.collected_at:%Y-%m-%d %H:%M} · {s.os_name} {s.os_version} · "
            f"Overall: {_ICONS[report.overall_severity]} {report.overall_severity.value.upper()}"
        ),
        "",
        "## Summary",
        f"- Uptime: {s.uptime_seconds // 86400}d {(s.uptime_seconds % 86400) // 3600}h",
        f"- Memory: {s.memory_used_gb} / {s.memory_total_gb} GB ({s.memory_percent_used}%)",
        f"- Reboot required: {'yes' if s.reboot_required else 'no'}",
    ]

    if s.disks:
        lines += ["", "## Disks", "| Mount | Used / Total | % |", "|---|---|---|"]
        for disk in s.disks:
            lines.append(f"| {disk.mount} | {disk.used_gb} / {disk.total_gb} GB | {disk.percent_used}% |")

    if s.pending_updates:
        lines += ["", "## Pending Updates"]
        for update in s.pending_updates:
            marker = " (security)" if update.is_security else ""
            lines.append(f"- {update.name}{marker}")

    if s.recent_errors:
        lines += ["", "## Recent Errors"]
        for error in s.recent_errors:
            lines.append(f"- `{error.occurred_at:%H:%M:%S}` [{error.source}] {error.message}")

    lines += ["", "## Findings"]
    if report.findings:
        for finding in report.findings:
            lines.append(f"- {_ICONS[finding.severity]} {finding.message}")
    else:
        lines.append(f"- {_ICONS[Severity.OK]} Nothing flagged")

    return "\n".join(lines)
