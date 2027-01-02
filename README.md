# System Health Report Generator

**What it is:** A tool that turns a computer's health into a report for a support ticket.

**Why it matters:** It saves a technician from collecting the same facts by hand.

**Skills:** Python, Docker, reporting

**How it was built:** with AI help.

![system-health-reporter main screenshot](screenshots/02-demo.png)

---

Collects a machine's disk, memory, uptime and pending-update state into a Markdown report a technician could attach straight to a ticket, with findings already flagged by severity.

> [!NOTE]
> This isn't based on any existing project or brief. I built it with AI help.

## Why build this

The first thing a technician usually does on a ticket like "my computer is slow" is pull the same handful of numbers — free disk space, memory pressure, how long since the last reboot, whether updates are pending. Doing that by hand every time doesn't scale past a handful of machines. This collects it once, decides what's actually worth flagging, and writes it out in a format that pastes cleanly into a ticket.

## Why `--demo` exists

The real collector (`health_report/collector.py`) reads the actual machine it runs on: hostname, real disk usage, real memory, real pending updates. I did not run the real collector against my own PC and publish that output — a hostname, disk layout and update list are specific to a real machine, and this is a public repo. Instead, every screenshot and every piece of sample output here comes from `--demo`, which feeds the exact same analysis and rendering code a synthetic snapshot instead. The logic being demonstrated is identical either way; only the data source changes.

## Run it

```bash
docker build -t health-reporter-lab .
docker run --rm health-reporter-lab pytest -q

docker run --rm health-reporter-lab healthcheck --demo   # synthetic data
docker run --rm health-reporter-lab healthcheck          # this container's real state
```

## What each piece does

| File | Job |
|---|---|
| `models.py` | Plain data: a `Snapshot` of a machine, the `Finding`s drawn from it |
| `collector.py` | The *only* module that reads a real machine (Linux: `psutil` + `apt` + `/var/run/reboot-required`) |
| `analyzer.py` | Turns a `Snapshot` into `Finding`s by threshold — disk/memory pressure, pending security updates, overdue reboot, long uptime |
| `render.py` | `Report` → Markdown |
| `cli.py` | `healthcheck` / `healthcheck --demo` |

## The report

![A synthetic machine with six findings](screenshots/02-demo.png)

Every number here is invented (see above), but the findings are real output of the real analyzer: a disk at 94.9% crosses the warning line, memory at 91.2% does too, two of three pending updates are security-flagged and the third isn't, and 45 days of uptime gets called out on its own.

## Tests

![18 tests passing](screenshots/01-tests.png)

18 tests on the analyzer and renderer — never on the collector itself, since the collector is the one piece that has to touch a real OS and isn't meaningfully testable without one. Keeping it as a thin, separate module (gather numbers, build a `Snapshot`, nothing else) is what makes everything downstream testable without a real machine at all.

## Not built (yet)

- Windows/macOS collectors — `collector.py` is Linux-only right now (`psutil` for disk/memory/uptime is already cross-platform; `apt` and `/var/run/reboot-required` are not, and would need a `platform.system()` branch to the equivalent Windows Update / macOS softwareupdate calls)
- Real log-error collection — `recent_errors` is wired through the whole pipeline and rendered when present, but `collector.py` doesn't populate it yet (would mean parsing `journalctl` or the Windows Event Log)
- Sending the report anywhere — right now it prints; attaching it to a ticket is still a copy-paste

## Limitations

- Thresholds (80%/95% disk, 85%/95% memory, 30 days uptime) are reasonable starting points, not tuned against any real fleet's baseline.
- `_collect_pending_updates` only understands `apt`. On a machine without it, pending updates are silently empty rather than erroring — which is deliberate (one missing piece of data shouldn't crash the whole report) but means "no updates" and "couldn't check" currently look the same.

## Key lessons

Separating `collector.py` from everything else was the actual design decision here, not an afterthought. Once collection is "read some real numbers, build one plain object," the hard part — deciding what counts as a problem and how to show it — becomes fully testable without ever touching a real OS, and it's also the part a help desk team would actually want to tune over time.
