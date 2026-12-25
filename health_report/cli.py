"""
health_report/cli.py

CLI entry point: `healthcheck` collects the current machine and
prints a Markdown report; `healthcheck --demo` runs the same pipeline
against synthetic data instead, so the tool's output can be shown
without exposing a real machine's details.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from health_report.analyzer import analyze
from health_report.collector import collect_snapshot
from health_report.models import DiskUsage, LogError, PendingUpdate, Snapshot
from health_report.render import render_markdown


def _demo_snapshot() -> Snapshot:
    return Snapshot(
        hostname="WKSTN-DEMO-07",
        os_name="Linux",
        os_version="6.1.0-demo",
        collected_at=datetime(2026, 1, 5, 9, 0),
        uptime_seconds=45 * 86400,
        memory_total_gb=16.0,
        memory_used_gb=14.6,
        disks=(
            DiskUsage(mount="/", total_gb=256.0, used_gb=243.0),
            DiskUsage(mount="/data", total_gb=512.0, used_gb=120.0),
        ),
        pending_updates=(
            PendingUpdate(name="openssl", is_security=True),
            PendingUpdate(name="libxml2", is_security=True),
            PendingUpdate(name="vim", is_security=False),
        ),
        recent_errors=(
            LogError(source="kernel", message="USB disconnect on port 3", occurred_at=datetime(2026, 1, 5, 8, 45)),
        ),
        reboot_required=True,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="healthcheck")
    parser.add_argument("--demo", action="store_true", help="Use synthetic data instead of this machine's real state.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    snapshot = _demo_snapshot() if args.demo else collect_snapshot()
    report = analyze(snapshot)
    print(render_markdown(report))
    return 1 if report.overall_severity.value == "critical" else 0


if __name__ == "__main__":
    sys.exit(main())
