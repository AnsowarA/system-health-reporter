from datetime import datetime

from health_report.analyzer import analyze
from health_report.models import DiskUsage, Snapshot
from health_report.render import render_markdown


def test_render_includes_hostname_and_overall_status():
    snapshot = Snapshot(
        hostname="test-host", os_name="Linux", os_version="1",
        collected_at=datetime(2026, 1, 1), uptime_seconds=0,
        memory_total_gb=16.0, memory_used_gb=4.0,
    )
    report = analyze(snapshot)
    markdown = render_markdown(report)
    assert "test-host" in markdown
    assert "OK" in markdown


def test_render_includes_disk_table_when_disks_present():
    snapshot = Snapshot(
        hostname="h", os_name="Linux", os_version="1",
        collected_at=datetime(2026, 1, 1), uptime_seconds=0,
        memory_total_gb=16.0, memory_used_gb=4.0,
        disks=(DiskUsage(mount="/", total_gb=100.0, used_gb=50.0),),
    )
    markdown = render_markdown(analyze(snapshot))
    assert "| / |" in markdown


def test_render_omits_disk_section_when_no_disks():
    snapshot = Snapshot(
        hostname="h", os_name="Linux", os_version="1",
        collected_at=datetime(2026, 1, 1), uptime_seconds=0,
        memory_total_gb=16.0, memory_used_gb=4.0,
    )
    markdown = render_markdown(analyze(snapshot))
    assert "## Disks" not in markdown
