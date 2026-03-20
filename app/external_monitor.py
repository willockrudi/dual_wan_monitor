import time
import json
import os
import sqlite3
import httpx
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '../monitor_active.db')
CONFIG_PATH = os.path.join(BASE_DIR, '../config.json')

# Placeholder for UptimeRobot or other external API integration
def fetch_external_status(wan_ip):
    # Simulate external check (replace with real API call)
    # Return dict: {"status": "UP"/"DOWN", "last_checked": timestamp, "details": {...}}
    # For now, always return UP
    return {"status": "UP", "last_checked": datetime.now().isoformat(), "details": {"source": "simulated"}}

def update_external_state(conn, circuit_name, status, last_checked, details):
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS external_state (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        circuit_name TEXT,
        status TEXT,
        last_checked TEXT,
        details_json TEXT
    )''')
    c.execute('DELETE FROM external_state WHERE circuit_name = ?', (circuit_name,))
    c.execute('INSERT INTO external_state (circuit_name, status, last_checked, details_json) VALUES (?, ?, ?, ?)',
              (circuit_name, status, last_checked, json.dumps(details)))
    conn.commit()

def external_monitor_loop():
    config = json.load(open(CONFIG_PATH))
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    while True:
        for circuit in config['wan_circuits']:
            ext = fetch_external_status(circuit['wan_ip'])
            update_external_state(conn, circuit['name'], ext['status'], ext['last_checked'], ext['details'])
        time.sleep(30)  # External check interval

if __name__ == "__main__":
    external_monitor_loop()
