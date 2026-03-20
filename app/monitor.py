from twilio.rest import Client as TwilioClient
def send_sms_alert(body, config):
    sms_cfg = config.get('alert_sms')
    if not sms_cfg:
        return
    try:
        client = TwilioClient(sms_cfg['account_sid'], sms_cfg['auth_token'])
        client.messages.create(
            body=body,
            from_=sms_cfg['from'],
            to=sms_cfg['to']
        )
    except Exception as e:
        print(f"SMS alert failed: {e}")
import yagmail
def send_alert(subject, body, config, event_type=None, circuit=None):
    email_cfg = config.get('alert_email')
    if not email_cfg:
        return
    try:
        yag = yagmail.SMTP(email_cfg['user'], email_cfg['password'])
        yag.send(email_cfg['to'], subject, body)
    except Exception as e:
        print(f"Email alert failed: {e}")
import time
import json
import os
import sqlite3
import subprocess
import httpx
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../monitor_active.db')
CONFIG_PATH = os.path.join(BASE_DIR, '../config.json')

STATE_MAP = {
    'UP': 'UP',
    'DEGRADED': 'UP',
    'DOWN': 'DOWN'
}

COVERAGE_MAP = {
    ('UP', 'UP'): 'BOTH PATHS AVAILABLE',
    ('DOWN', 'UP'): 'BACKUP ONLY AVAILABLE',
    ('UP', 'DOWN'): 'PRIMARY ONLY AVAILABLE',
    ('DOWN', 'DOWN'): 'NO INTERNET PATHS AVAILABLE'
}

def load_config():
    with open(CONFIG_PATH, 'r') as f:
        return json.load(f)

def ping(host, timeout=2):
    try:
        # Windows: '-n 1', Linux: '-c 1'
        param = '-n' if os.name == 'nt' else '-c'
        result = subprocess.run(['ping', param, '1', '-W', str(timeout), host], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return result.returncode == 0
    except Exception:
        return False

def http_probe(url, timeout=2.5):
    try:
        r = httpx.get(url, timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False

def probe_circuit(circuit, http_timeout):
    icmp_results = [ping(target) for target in circuit['icmp_targets']]
    http_results = [http_probe(url, timeout=http_timeout) for url in circuit['http_targets']]
    total = len(icmp_results) + len(http_results)
    success = sum(icmp_results) + sum(http_results)
    ratio = (success / total) * 100
    if ratio >= 80:
        return 'UP'
    elif ratio >= 40:
        return 'DEGRADED'
    else:
        return 'DOWN'

def update_state(att, comcast, conn):
    att_disp = STATE_MAP[att]
    comcast_disp = STATE_MAP[comcast]
    coverage = COVERAGE_MAP[(att_disp, comcast_disp)]
    now = datetime.now().isoformat()
    c = conn.cursor()
    c.execute('DELETE FROM current_state')
    c.execute('INSERT INTO current_state (att_status, comcast_status, wan_coverage, last_update) VALUES (?, ?, ?, ?)',
              (att_disp, comcast_disp, coverage, now))
    conn.commit()
    return att_disp, comcast_disp, coverage, now

def log_event(conn, description, details=None):
    now = datetime.now().isoformat()
    c = conn.cursor()
    c.execute('INSERT INTO events (timestamp, description, details_json) VALUES (?, ?, ?)',
              (now, description, json.dumps(details or {})))
    conn.commit()

def monitor_loop():
    config = load_config()
    probe_interval = config.get('probe_interval_seconds', 5)
    http_timeout = config.get('http_timeout_seconds', 2.5)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    last_att = last_comcast = None
    last_month = datetime.now().strftime('%Y_%m')
    while True:
        # --- Archive rotation check ---
        now_dt = datetime.now()
        current_month = now_dt.strftime('%Y_%m')
        if current_month != last_month:
            # Archive current DB
            conn.close()
            archive_name = f"../monitor_{last_month}.db"
            active_db_path = os.path.join(BASE_DIR, '../monitor_active.db')
            archive_db_path = os.path.join(BASE_DIR, archive_name)
            import shutil
            shutil.copy2(active_db_path, archive_db_path)
            # Reinitialize active DB
            from app import db_init
            db_init.init_db()
            conn = sqlite3.connect(DB_PATH, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            last_month = current_month
            log_event(conn, f"Monthly archive rotation: {archive_name}")
        # --- Monitoring logic ---
        att_state = probe_circuit(config['wan_circuits'][0], http_timeout)
        comcast_state = probe_circuit(config['wan_circuits'][1], http_timeout)
        att_disp, comcast_disp, coverage, now = update_state(att_state, comcast_state, conn)
        # Log events on state change and send alerts
        if last_att != att_disp:
            log_event(conn, f"AT&T {att_disp}")
            send_alert(f"AT&T {att_disp}", f"AT&T changed to {att_disp} at {now}", config, event_type="state", circuit="att")
            send_sms_alert(f"AT&T changed to {att_disp} at {now}", config, event_type="state", circuit="att")
        if last_comcast != comcast_disp:
            log_event(conn, f"COMCAST {comcast_disp}")
            send_alert(f"COMCAST {comcast_disp}", f"Comcast changed to {comcast_disp} at {now}", config, event_type="state", circuit="comcast")
            send_sms_alert(f"Comcast changed to {comcast_disp} at {now}", config, event_type="state", circuit="comcast")
        # Log WAN coverage changes
        if last_att is not None and last_comcast is not None:
            prev_coverage = COVERAGE_MAP[(last_att, last_comcast)]
            if prev_coverage != coverage:
                log_event(conn, f"WAN COVERAGE → {coverage}")
                send_alert(f"WAN COVERAGE {coverage}", f"WAN coverage changed to {coverage} at {now}", config, event_type="coverage")
                send_sms_alert(f"WAN coverage changed to {coverage} at {now}", config, event_type="coverage")
        last_att, last_comcast = att_disp, comcast_disp
        time.sleep(probe_interval)

if __name__ == "__main__":
    monitor_loop()
