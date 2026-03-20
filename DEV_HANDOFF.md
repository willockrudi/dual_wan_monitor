# Dual WAN Monitor – Developer Handoff Document

## Project Overview
This project is a Dual WAN Monitor designed for operational visibility and alerting of two internet circuits. It features a FastAPI backend, SQLite logging, monthly archive rotation, external and local circuit health validation, and a modern, branded wallboard UI. The system is intended for production use, with robust alerting, analytics, audit logging, and multi-user support.

## What Has Been Built
- **Backend:**
  - Python 3.12, FastAPI, Uvicorn
  - Core monitor loop (probe, event/incident logging, alerting)
  - SQLite database with monthly archive rotation
  - External validation (httpx)
  - Search/filter endpoints
  - CSV/JSON export
  - Analytics endpoints
  - Audit log (admin actions, user logins, config changes)
  - Multi-user authentication (admin/user roles)
  - Alerting (email via yagmail, SMS via Twilio)
  - Configurable via config.json

- **Frontend:**
  - Responsive wallboard UI (Jinja2 templates)
  - Custom company logo, dark/light mode, printable
  - Detail and dashboard views
  - Search, filter, and export features

- **Ops/Packaging:**
  - requirements.txt for dependencies
  - README.md and PHASE_PLAN.md for documentation
  - .venv for Python isolation

## Current Status
- All core features are implemented and tested locally.
- Branding and UI polish are complete.
- Documentation is up to date.
- The server runs and is accessible locally.
- Remote access is pending final deployment on the correct laptop.

## What Needs To Be Done Next
1. **Deployment on Target Machine:**
   - Move the project folder to the correct laptop/server.
   - Set up Python 3.12 and create a virtual environment.
   - Install dependencies: `pip install -r requirements.txt`
   - Ensure the app/ directory is present and run from the project root.
   - Start the server:
     ```
     PYTHONPATH=. python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 7826
     ```

2. **Network & Firewall Configuration:**
   - Open port 7826 on the firewall: `sudo ufw allow 7826/tcp`
   - Confirm the server is listening on 0.0.0.0:7826
   - Test local and remote access to the wallboard UI

3. **Productionization (Optional):**
   - Remove `--reload` for production
   - Use a process manager (systemd, supervisor, etc.)
   - Set up HTTPS (reverse proxy with Nginx/Apache or use certs directly)
   - Harden config.json (secrets, admin credentials)

4. **Final Testing:**
   - Validate all features (monitoring, alerting, analytics, audit, multi-user)
   - Confirm branding and UI on all target devices
   - Review logs and error handling

## Handoff Notes
- All code is in the `dual_wan_monitor` folder.
- See README.md and PHASE_PLAN.md for operator and developer documentation.
- Contact the original developer for any architectural or design clarifications.

---

**End of Handoff Document**
