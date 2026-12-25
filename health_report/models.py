"""
health_report/models.py

The shape of a system health snapshot and the report built from it.
Collection (platform-specific, reading the real machine) is kept
separate from these plain dataclasses so the report-building and
severity logic can be tested without touching any real OS.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Severity(Enum):
    OK = "ok"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass(frozen=True, slots=True)
class DiskUsage:
    mount: str
    total_gb: float
    used_gb: float

    @property
    def percent_used(self) -> float:
        if self.total_gb == 0:
            return 0.0
        return round((self.used_gb / self.total_gb) * 100, 1)


@dataclass(frozen=True, slots=True)
class PendingUpdate:
    name: str
    is_security: bool


@dataclass(frozen=True, slots=True)
class LogError:
    source: str
    message: str
    occurred_at: datetime


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Everything collected from one machine at one point in time."""

    hostname: str
    os_name: str
    os_version: str
    collected_at: datetime
    uptime_seconds: int
    memory_total_gb: float
    memory_used_gb: float
    disks: tuple[DiskUsage, ...] = field(default_factory=tuple)
    pending_updates: tuple[PendingUpdate, ...] = field(default_factory=tuple)
    recent_errors: tuple[LogError, ...] = field(default_factory=tuple)
    reboot_required: bool = False

    @property
    def memory_percent_used(self) -> float:
        if self.memory_total_gb == 0:
            return 0.0
        return round((self.memory_used_gb / self.memory_total_gb) * 100, 1)


@dataclass(frozen=True, slots=True)
class Finding:
    severity: Severity
    message: str


@dataclass(frozen=True, slots=True)
class Report:
    snapshot: Snapshot
    findings: tuple[Finding, ...]

    @property
    def overall_severity(self) -> Severity:
        if any(f.severity is Severity.CRITICAL for f in self.findings):
            return Severity.CRITICAL
        if any(f.severity is Severity.WARNING for f in self.findings):
            return Severity.WARNING
        return Severity.OK
