from datetime import datetime

from health_report.models import DiskUsage, Finding, Report, Severity, Snapshot


def make_snapshot(**overrides):
    defaults = {
        "hostname": "h", "os_name": "Linux", "os_version": "1",
        "collected_at": datetime(2026, 1, 1), "uptime_seconds": 0,
        "memory_total_gb": 16.0, "memory_used_gb": 8.0,
    }
    defaults.update(overrides)
    return Snapshot(**defaults)


def test_disk_percent_used():
    disk = DiskUsage(mount="/", total_gb=100.0, used_gb=75.0)
    assert disk.percent_used == 75.0


def test_disk_percent_used_zero_total_is_zero_not_divide_by_zero():
    disk = DiskUsage(mount="/", total_gb=0.0, used_gb=0.0)
    assert disk.percent_used == 0.0


def test_memory_percent_used():
    snapshot = make_snapshot(memory_total_gb=16.0, memory_used_gb=4.0)
    assert snapshot.memory_percent_used == 25.0


def test_report_overall_severity_is_worst_finding():
    snapshot = make_snapshot()
    report = Report(snapshot=snapshot, findings=(
        Finding(Severity.WARNING, "a"),
        Finding(Severity.CRITICAL, "b"),
    ))
    assert report.overall_severity is Severity.CRITICAL


def test_report_overall_severity_ok_with_no_findings():
    report = Report(snapshot=make_snapshot(), findings=())
    assert report.overall_severity is Severity.OK
