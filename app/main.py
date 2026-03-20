from fastapi import FastAPI
# --- Imports ---
from fastapi.responses import HTMLResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi import Request

app = FastAPI()

# Custom 404 handler
@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return HTMLResponse('<h2>404 - Page Not Found</h2><p>The page you requested does not exist.</p><a href="/dashboard">Go to Dashboard</a>', status_code=404)
    return HTMLResponse(f"<h2>Error {exc.status_code}</h2><p>{exc.detail}</p>", status_code=exc.status_code)
from fastapi import FastAPI
# --- Imports ---
from fastapi import Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import sqlite3
import json
import os
from datetime import datetime
import csv
from io import StringIO
import shutil
import traceback


app = FastAPI()

# Set up Jinja2 templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Redirect root URL to /dashboard (must be after app is defined)
from fastapi.responses import RedirectResponse
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/dashboard")

# --- Route definitions (moved below app initialization) ---
@app.get("/users", response_class=HTMLResponse)
def users(request: Request):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cur.fetchall()
    conn.close()
    user_rows = []
    for row in users:
        user_rows.append({
            "username": row["username"],
            "role": row["role"],
            "created_at": row["created_at"]
        })
    return templates.TemplateResponse("users.html", {
        "request": request,
        "user_rows": user_rows
    })

@app.get("/help", response_class=HTMLResponse)
def help_page(request: Request):
    # Load documentation from README and DEV_HANDOFF
    base_dir = os.path.dirname(os.path.abspath(__file__))
    readme_path = os.path.join(base_dir, '../README.md')
    handoff_path = os.path.join(base_dir, '../DEV_HANDOFF.md')
    readme = ""
    handoff = ""
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            readme = f.read()
    except Exception:
        readme = "README.md not found."
    try:
        with open(handoff_path, 'r', encoding='utf-8') as f:
            handoff = f.read()
    except Exception:
        handoff = "DEV_HANDOFF.md not found."
    return templates.TemplateResponse("help.html", {
        "request": request,
        "readme": readme,
        "handoff": handoff
    })

from . import monitor

@app.get("/manual-test", response_class=HTMLResponse)
def manual_test(request: Request, target: str = None, result: str = None):
    return templates.TemplateResponse("manual_test.html", {
        "request": request,
        "target": target,
        "result": result
    })

@app.post("/manual-test", response_class=HTMLResponse)
def manual_test_post(request: Request, target: str = Form(...)):
    # Run ping test
    success = monitor.ping(target)
    result = f"Ping to {target}: {'Success' if success else 'Failed'}"
    return manual_test(request, target=target, result=result)

@app.get("/notifications", response_class=HTMLResponse)
def notifications(request: Request):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 50")
    events = cur.fetchall()
    conn.close()
    notif_rows = []
    for row in events:
        notif_rows.append({
            "timestamp": row["timestamp"],
            "description": row["description"],
            "details": row["details_json"]
        })
    return templates.TemplateResponse("notifications.html", {
        "request": request,
        "notif_rows": notif_rows
    })

@app.get("/system-health", response_class=HTMLResponse)
def system_health(request: Request):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM current_state ORDER BY last_update DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()
    # ...existing code if needed...
    return HTMLResponse("System health endpoint (not used in UI)")

# --- Main status page ---
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    # Robust error handling for config
    try:
        config = get_config()
    except Exception:
        config = {}
    alert_email = config.get('alert_email', {}) if config else {}
    alert_sms = config.get('alert_sms', {}) if config else {}
    alert_rules = config.get('alert_rules', []) if config else []
    # Robust error handling for DB events
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 10")
        events = cur.fetchall()
        conn.close()
    except Exception:
        events = []
    # Health check
    health = "ok"
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        conn.close()
    except Exception:
        health = "error"
    # System health (from current_state)
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM current_state ORDER BY last_update DESC LIMIT 1")
        row = cur.fetchone()
        conn.close()
        state = None
        if row:
            state = {
                "att_status": row["att_status"],
                "comcast_status": row["comcast_status"],
                "wan_coverage": row["wan_coverage"],
                "last_update": row["last_update"]
            }
        else:
            state = None
    except Exception:
        state = None
    # Provide incidents as empty list for template compatibility
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "alert_email": alert_email,
        "alert_sms": alert_sms,
        "alert_rules": alert_rules,
        "events": events,
        "health": health,
        "state": state,
        "incidents": []
    })

# --- Logs page ---
@app.get("/audit", response_class=HTMLResponse)
def audit_log(request: Request):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 50")
    logs = cur.fetchall()
    conn.close()
    return templates.TemplateResponse("audit.html", {"request": request, "logs": logs})

# --- Settings page ---
@app.get("/settings", response_class=HTMLResponse)
def settings(request: Request):
    config = get_config()
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "config": config
    })


# Add a new email
@app.post("/settings/add", response_class=HTMLResponse)
def add_email(request: Request, new_email: str = Form(...)):
    config = get_config()
    emails = config.get('alert_email', {}).get('user', [])
    if isinstance(emails, str):
        emails = [emails]
    if new_email and new_email not in emails:
        emails.append(new_email)
    config['alert_email']['user'] = emails
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)
    return templates.TemplateResponse("settings.html", {"request": request, "config": config})

# Edit an existing email
@app.post("/settings/edit", response_class=HTMLResponse)
def edit_email(request: Request, old_email: str = Form(...), new_email: str = Form(...)):
    config = get_config()
    emails = config.get('alert_email', {}).get('user', [])
    if isinstance(emails, str):
        emails = [emails]
    emails = [new_email if e == old_email else e for e in emails]
    config['alert_email']['user'] = emails
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)
    return templates.TemplateResponse("settings.html", {"request": request, "config": config})

# Delete an email
@app.post("/settings/delete", response_class=HTMLResponse)
def delete_email(request: Request, email: str = Form(...)):
    config = get_config()
    emails = config.get('alert_email', {}).get('user', [])
    if isinstance(emails, str):
        emails = [emails]
    emails = [e for e in emails if e != email]
    config['alert_email']['user'] = emails
    with open(CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)
    return templates.TemplateResponse("settings.html", {"request": request, "config": config})
    active_db_path = os.path.join(BASE_DIR, '../monitor_active.db')
    now = datetime.now()
    archive_name = f"../monitor_{now.strftime('%Y_%m')}_manual.db"
    archive_db_path = os.path.join(BASE_DIR, archive_name)
    shutil.copy2(active_db_path, archive_db_path)
    from app import db_init
    db_init.init_db()
    # Audit log
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO audit_log (timestamp, username, action, details) VALUES (?, ?, ?, ?)",
              (now.isoformat(), username, "rotate_archive", archive_name))
    conn.commit()
    conn.close()
    return {"status": "rotated", "archive": archive_name}

@app.get("/audit", response_class=HTMLResponse)
def audit_log(request: Request):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 50")
    logs = cur.fetchall()
    conn.close()
    return templates.TemplateResponse("audit.html", {"request": request, "logs": logs})


# Define BASE_DIR and DB_PATH before any usage
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../monitor_active.db')
CONFIG_PATH = os.path.join(BASE_DIR, '../config.json')
ARCHIVE_DIR = os.path.join(BASE_DIR, '../')
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# --- Utility functions ---
def get_config():
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def get_db_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# --- API & UI routes ---
@app.get("/", response_class=HTMLResponse)
def wallboard(request: Request):
    # Placeholder: fetch current state from DB
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM current_state LIMIT 1")
    state = cur.fetchone()
    cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 5")
    events = cur.fetchall()
    conn.close()
    return templates.TemplateResponse("wallboard.html", {"request": request, "state": state, "events": events, "now": datetime.now()})

@app.get("/detail", response_class=HTMLResponse)
def detail(request: Request, archive: str = None, search: str = None):
    db_path = DB_PATH if not archive else os.path.join(ARCHIVE_DIR, archive)
    conn = get_db_connection(db_path)
    cur = conn.cursor()
    # Filter events/incidents by search if provided
    if search:
        cur.execute("SELECT * FROM events WHERE description LIKE ? ORDER BY timestamp DESC LIMIT 100", (f"%{search}%",))
        events = cur.fetchall()
        cur.execute("SELECT * FROM incidents WHERE description LIKE ? ORDER BY opened DESC LIMIT 20", (f"%{search}%",))
        incidents = cur.fetchall()
    else:
        cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT 100")
        events = cur.fetchall()
        cur.execute("SELECT * FROM incidents ORDER BY opened DESC LIMIT 20")
        incidents = cur.fetchall()
    # Fetch external state (if table exists)
    try:
        cur.execute("SELECT * FROM external_state")
        external_states = cur.fetchall()
    except sqlite3.OperationalError:
        external_states = []
    conn.close()
    # Discover archives
    archives = [f for f in os.listdir(ARCHIVE_DIR) if f.startswith('monitor_') and f.endswith('.db')]
    return templates.TemplateResponse(
        "detail.html",
        {
            "request": request,
            "events": events,
            "incidents": incidents,
            "external_states": external_states,
            "archives": archives,
            "active_archive": archive or 'monitor_active.db',
            "search": search
        }
    )
