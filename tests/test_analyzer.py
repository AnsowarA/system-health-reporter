from datetime import datetime

from health_report.analyzer import analyze
from health_report.models import DiskUsage, LogError, PendingUpdate, Severity, Snapshot


def make_snapshot(**overrides):
    defaults = {
        "hostname": "h", "os_name": "Linux", "os_version": "1",
        "collected_at": datetime(2026, 1, 1), "uptime_seconds": 0,
        "memory_total_gb": 16.0, "memory_used_gb": 4.0,
    }
    defaults.update(overrides)
    return Snapshot(**defaults)


def test_disk_under_warning_threshold_is_not_flagged():
    snapshot = make_snapshot(disks=(DiskUsage(mount="/", total_gb=100.0, used_gb=50.0),))
    report = analyze(snapshot)
    assert report.findings == ()


def test_disk_over_warning_threshold_is_warning():
    snapshot = make_snapshot(disks=(DiskUsage(mount="/", total_gb=100.0, used_gb=85.0),))
    report = analyze(snapshot)
    assert len(report.findings) == 1
    assert report.findings[0].severity is Severity.WARNING


def test_disk_over_critical_threshold_is_critical():
    snapshot = make_snapshot(disks=(DiskUsage(mount="/", total_gb=100.0, used_gb=96.0),))
    report = analyze(snapshot)
    assert report.findings[0].severity is Severity.CRITICAL


def test_memory_pressure_flagged():
    snapshot = make_snapshot(memory_total_gb=16.0, memory_used_gb=15.5)
    report = analyze(snapshot)
    assert any(f.severity is Severity.CRITICAL for f in report.findings)


def test_security_update_flagged_but_non_security_is_not():
    snapshot = make_snapshot(pending_updates=(
        PendingUpdate(name="openssl", is_security=True),
        PendingUpdate(name="vim", is_security=False),
    ))
    report = analyze(snapshot)
    assert len(report.findings) == 1
    assert "openssl" in report.findings[0].message
    assert "vim" not in report.findings[0].message


def test_no_pending_updates_no_finding():
    snapshot = make_snapshot(pending_updates=())
    report = analyze(snapshot)
    assert report.findings == ()


def test_reboot_required_flagged():
    snapshot = make_snapshot(reboot_required=True)
    report = analyze(snapshot)
    assert any("reboot" in f.message.lower() for f in report.findings)


def test_long_uptime_flagged():
    snapshot = make_snapshot(uptime_seconds=40 * 86400)
    report = analyze(snapshot)
    assert any("uptime" in f.message.lower() for f in report.findings)


def test_short_uptime_not_flagged():
    snapshot = make_snapshot(uptime_seconds=2 * 86400)
    report = analyze(snapshot)
    assert report.findings == ()


def test_recent_errors_flagged():
    snapshot = make_snapshot(recent_errors=(
        LogError(source="kernel", message="oops", occurred_at=datetime(2026, 1, 1, 10, 0)),
    ))
    report = analyze(snapshot)
    assert any("error" in f.message.lower() for f in report.findings)
