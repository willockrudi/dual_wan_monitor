# Dual WAN Monitor — Phase Plan & Development Notes

## Project Context
- **Primary:** AT&T (12.226.109.226)
- **Backup:** Comcast (152.193.153.226)
- **Local Wallboard:** Windows 11, Python + FastAPI + SQLite

## Locked Scope
- Wallboard: AT&T, Comcast, WAN Coverage (UP/DOWN only)
- Backend: Computes richer health, but only UP/DOWN shown
- Validation: External (WAN IPs), Local (ICMP + HTTP)
- UI: Sparse, legible at 8ft on 16" display
- Logs: SQLite, JSON details, monthly archive

## Phase Plan
| Phase | Objective | Exit Condition |
|-------|-----------|---------------|
| 1 | Harden core monitor | Stable state, clean events, reliable restarts |
| 2 | External validation | Per-circuit external status, disagreement logic |
| 3 | Archive/search | Monthly rotation, archive selector, search |
| 4 | Wallboard polish | Readable, large, minimal, event strip |
| 5 | Ops packaging | Windows launch, logs, runbook |
| 6 | Extensions | Exports, screenshots, analytics |
| 7 | Feature expansion | Analytics, Incident History, Navigation, Settings, System Health, Notifications, Manual Test/Diagnostics, Documentation/Help, User Management |

## Phase Details
### Phase 1 — Harden the Core Monitor
- Deterministic probe loop, always updates state
- Event/incident writer, clean open/close
- Health-checks: ping, HTTP, config, DB reconnect
- Document HTTP endpoints

### Phase 2 — External Validation Integration
- Integrate UptimeRobot (or similar) for WAN IPs
- Store external state, last check, context
- Expose disagreement logic in detail view
- Isolate external polling from core loop

### Phase 3 — Archive and Search Workflow
- Month-based SQLite rotation, archive discovery
- Archive selector in /detail
- Document archive naming, storage, backup
- Admin route to force rotation

### Phase 4 — Wallboard Polish
- Refine layout for 16"/8ft: type, spacing
- Tune packet-flow motion, event strip
- Stale-data warning if monitor stalls

### Phase 5 — Ops Packaging
- Windows launch path, shortcut, folders
- Rotating logs, separate from SQLite
- Operator runbook: start/stop, DB, health
- Config validation at startup

### Phase 6 — Nice-to-Have Extensions
- CSV/JSON export, screenshot capture
- Daily summary, incident rollups, trends
- Cross-archive search (after DB perf proven)

### Phase 7 — Feature Expansion (In Progress)
- Analytics/Trends page scaffolded and integrated
- Incident History page scaffolded and integrated
- Navigation updated across all templates
- Next: Settings, System Health, Notifications, Manual Test/Diagnostics, Documentation/Help, User Management

## Acceptance Checklist
- [ ] Runs 1+ business day, no stalls/corruption
- [ ] Correct state transitions/events
- [ ] Archive rotation, readable archives
- [ ] Wallboard readable at distance
- [ ] Outage leaves searchable evidence
- [ ] Windows startup path documented

---
For full requirements and locked decisions, see the project notes or ask for the latest system definition.
