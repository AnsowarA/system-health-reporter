"""
health_report/collector.py

The only module that reads a real machine. Everything else in this
project works on a Snapshot built from plain data, so it can be
tested without ever calling anything here.

Built for Linux (what the demo and tests actually run on); see the
README's Limitations for what a Windows/macOS collector would need
to add instead.
"""

from __future__ import annotations

import platform
import re
import socket
import subprocess
import time
from datetime import datetime
from pathlib import Path

import psutil

from health_report.models import DiskUsage, PendingUpdate, Snapshot


def collect_snapshot() -> Snapshot:
    memory = psutil.virtual_memory()
    boot_time = psutil.boot_time()

    return Snapshot(
        hostname=socket.gethostname(),
        os_name=platform.system(),
        os_version=platform.release(),
        collected_at=datetime.now(),
        uptime_seconds=int(time.time() - boot_time),
        memory_total_gb=round(memory.total / (1024**3), 2),
        memory_used_gb=round((memory.total - memory.available) / (1024**3), 2),
        disks=tuple(_collect_disks()),
        pending_updates=tuple(_collect_pending_updates()),
        recent_errors=(),  # left for a future iteration; see README
        reboot_required=Path("/var/run/reboot-required").exists(),
    )


_IGNORED_MOUNT_PREFIXES = ("/etc", "/proc", "/sys", "/dev")


def _collect_disks() -> list[DiskUsage]:
    disks = []
    for partition in psutil.disk_partitions(all=False):
        if partition.mountpoint.startswith(_IGNORED_MOUNT_PREFIXES):
            continue  # bind-mounted config files show up as their own "partition" in a container
        try:
            usage = psutil.disk_usage(partition.mountpoint)
        except (PermissionError, OSError):
            continue
        disks.append(
            DiskUsage(
                mount=partition.mountpoint,
                total_gb=round(usage.total / (1024**3), 2),
                used_gb=round(usage.used / (1024**3), 2),
            )
        )
    return disks


_SECURITY_MARKER = re.compile(r"-security")


def _collect_pending_updates() -> list[PendingUpdate]:
    """Best-effort: uses apt if present, returns [] otherwise rather than failing."""
    try:
        result = subprocess.run(
            ["apt", "list", "--upgradable"], check=False, capture_output=True, text=True, timeout=10
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []

    updates = []
    for line in result.stdout.splitlines():
        if "/" not in line or line.startswith("Listing..."):
            continue
        name = line.split("/", 1)[0]
        updates.append(PendingUpdate(name=name, is_security=bool(_SECURITY_MARKER.search(line))))
    return updates
