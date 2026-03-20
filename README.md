- Download all events as JSON: `/export/events.json` (optionally add `?archive=monitor_YYYY_MM.db`)

## Cross-Archive Search

- To search across all archives, repeat your search in each archive using the selector in `/detail`.
- (Future: automate cross-archive search if DB performance allows.)
## Data Export

- Download all events as CSV: `/export/events.csv` (optionally add `?archive=monitor_YYYY_MM.db`)
- Download all events as JSON: `/export/events.json` (optionally add `?archive=monitor_YYYY_MM.db`)
# Dual WAN Monitor

A local wallboard and event log for monitoring AT&T (primary) and Comcast (backup) WAN connections. Built with Python, FastAPI, and SQLite. Designed for Windows deployment with a large, legible UI.

## Features
- Monitors AT&T and Comcast WANs using ICMP and HTTP probes
- Wallboard UI with UP/DOWN status, packet lanes, and event strip
- Detail view for logs, incidents, and archive selection
- SQLite event and incident logging with monthly archive rotation
- Configurable WAN IPs and probe targets
- Windows-compatible (subprocess ping, file paths)

## Quick Start
1. Install Python 3.10+
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`
4. Visit http://localhost:8787/

## Operator Notes
- Wallboard: `/`
- Detail/log view: `/detail`
- Config: `config.json`
- Active DB: `monitor_active.db`
- Archives: `monitor_YYYY_MM.db`


## Archive and Search Usage

- The system automatically rotates the active database each month, archiving it as `monitor_YYYY_MM.db`.
- To view historical data, use the archive selector in the `/detail` view.
- Use the search box in `/detail` to filter events and incidents by keyword across any archive.

## Troubleshooting

- If the wallboard shows a "STALE DATA" warning, the monitor may have stalled. Restart the monitor process.
- If no data appears, check that `monitor_active.db` exists and is writable.
- For Windows, ensure Python and all dependencies are installed, and use the provided virtual environment.


## Operator Runbook

### Start/Stop
- To start: activate the virtual environment and run the monitor (see Quick Start).
- To stop: terminate the Python process running the monitor.

### Database & Archives
- Active DB: `monitor_active.db` (current month)
- Archives: `monitor_YYYY_MM.db` (auto), `monitor_YYYY_MM_manual.db` (manual)
- To force archive rotation: POST to `/admin/rotate_archive` (see API docs)

### Health & Troubleshooting
- Wallboard shows "STALE DATA" if monitor stalls.
- Check logs and DB file permissions if data is missing.

### Config
- Edit `config.json` for probe targets and intervals.
- Validate config before restart.
