"""
health_report/analyzer.py

Turn a raw Snapshot into Findings a technician would actually act on:
low disk space, high memory pressure, pending security updates, a
reboot that's overdue, recent errors worth a second look.

Thresholds are a starting point, not a standard — a real deployment
tunes these from its own fleet's normal baseline.
"""

from __future__ import annotations

from health_report.models import Finding, Report, Severity, Snapshot

DISK_WARNING_PERCENT = 80.0
DISK_CRITICAL_PERCENT = 95.0
MEMORY_WARNING_PERCENT = 85.0
MEMORY_CRITICAL_PERCENT = 95.0
UPTIME_WARNING_DAYS = 30


def analyze(snapshot: Snapshot) -> Report:
    findings: list[Finding] = []

    for disk in snapshot.disks:
        if disk.percent_used >= DISK_CRITICAL_PERCENT:
            findings.append(Finding(Severity.CRITICAL, f"{disk.mount} is {disk.percent_used}% full"))
        elif disk.percent_used >= DISK_WARNING_PERCENT:
            findings.append(Finding(Severity.WARNING, f"{disk.mount} is {disk.percent_used}% full"))

    if snapshot.memory_percent_used >= MEMORY_CRITICAL_PERCENT:
        findings.append(Finding(Severity.CRITICAL, f"Memory usage is {snapshot.memory_percent_used}%"))
    elif snapshot.memory_percent_used >= MEMORY_WARNING_PERCENT:
        findings.append(Finding(Severity.WARNING, f"Memory usage is {snapshot.memory_percent_used}%"))

    security_updates = [u for u in snapshot.pending_updates if u.is_security]
    if security_updates:
        names = ", ".join(u.name for u in security_updates)
        findings.append(Finding(Severity.WARNING, f"{len(security_updates)} pending security update(s): {names}"))

    if snapshot.reboot_required:
        findings.append(Finding(Severity.WARNING, "A reboot is required to finish applying updates"))

    uptime_days = snapshot.uptime_seconds / 86400
    if uptime_days >= UPTIME_WARNING_DAYS:
        findings.append(Finding(Severity.WARNING, f"Uptime is {uptime_days:.0f} days without a reboot"))

    if snapshot.recent_errors:
        findings.append(Finding(Severity.WARNING, f"{len(snapshot.recent_errors)} recent error(s) in the system log"))

    return Report(snapshot=snapshot, findings=tuple(findings))
