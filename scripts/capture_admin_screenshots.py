# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import time
import json
import base64
import urllib.request
import subprocess
import websocket

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_URL = "http://127.0.0.1:8000"

from backend.app.auth import create_access_token
from backend.app.database import SessionLocal
from backend.app.models import User

db = SessionLocal()
user_admin = db.query(User).filter(User.is_admin == 1).first()
if not user_admin:
    user_admin = db.query(User).first()
    user_admin.is_admin = 1
    db.commit()

admin_token = create_access_token(data={"sub": user_admin.email})
admin_user_data = {
    "id": user_admin.id,
    "email": user_admin.email,
    "full_name": user_admin.full_name or "Sumit Gounder",
    "is_admin": True
}

OUTPUT_DIRS = [
    r"reports/screenshots",
    r"C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\screenshots"
]

for d in OUTPUT_DIRS:
    os.makedirs(d, exist_ok=True)

def send_cdp(ws, method, params=None, msg_id=1):
    req = {"id": msg_id, "method": method}
    if params:
        req["params"] = params
    ws.send(json.dumps(req))
    while True:
        resp = json.loads(ws.recv())
        if resp.get("id") == msg_id:
            return resp

def evaluate_js(ws, expr, msg_id=100):
    res = send_cdp(ws, "Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, msg_id=msg_id)
    return res.get("result", {}).get("result", {}).get("value")

def capture_admin_views():
    scenarios = [
        # (filename, tab, width, height, theme, post_action_js)
        ("admin_1440x900_overview_light.png", "overview", 1440, 900, "light", None),
        ("admin_1440x900_overview_dark.png", "overview", 1440, 900, "dark", None),
        ("admin_1440x900_candidates_light.png", "users", 1440, 900, "light", None),
        ("admin_1440x900_interviews_light.png", "interviews", 1440, 900, "light", None),
        ("admin_1440x900_questions_light.png", "questions", 1440, 900, "light", None),
        ("admin_1440x900_system_health_light.png", "health", 1440, 900, "light", None),
        ("admin_1440x900_inspect_drawer_light.png", "interviews", 1440, 900, "light", "openAdminSessionDetailModal(1);"),
        ("admin_1440x900_delete_type_confirm_modal.png", "users", 1440, 900, "light", "openAdminDeleteUserModal(2, 'candidate@test.com');"),
        ("admin_1024x768_overview_light.png", "overview", 1024, 768, "light", None),
        ("admin_768x1024_overview_dark.png", "overview", 768, 1024, "dark", None),
        ("admin_360x800_overview_light.png", "overview", 360, 800, "light", None),
    ]

    for i, (filename, tab, width, height, theme, post_action) in enumerate(scenarios):
        port = 9620 + i
        user_data_dir = f"C:/tmp/chrome_admin_snap_{i}_{port}"
        proc = subprocess.Popen([
            CHROME_PATH,
            f"--remote-debugging-port={port}",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--window-size={width},{height}",
            f"--user-data-dir={user_data_dir}",
            "about:blank"
        ])

        try:
            time.sleep(1.2)
            resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list")
            tabs = json.loads(resp.read().decode())
            ws = websocket.create_connection(tabs[0]["webSocketDebuggerUrl"])
            send_cdp(ws, "Page.enable", {}, msg_id=1)
            send_cdp(ws, "Network.enable", {}, msg_id=2)
            send_cdp(ws, "Network.setCacheDisabled", {"cacheDisabled": True}, msg_id=3)

            # Navigate to base to establish domain origin for localStorage
            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/"}, msg_id=10)
            time.sleep(1.0)

            user_str = json.dumps(admin_user_data)
            js_setup = f"""
                localStorage.setItem('auth_token', '{admin_token}');
                localStorage.setItem('ai_interview_token', '{admin_token}');
                localStorage.setItem('auth_user', JSON.stringify({user_str}));
                localStorage.setItem('ai_interview_user', JSON.stringify({user_str}));
                localStorage.setItem('ai_interview_theme', '{theme}');
                document.documentElement.setAttribute('data-theme', '{theme}');
            """
            evaluate_js(ws, js_setup, msg_id=15)

            # Navigate to /admin
            target_url = f"{BASE_URL}/admin?theme={theme}&_t={int(time.time()*1000)}"
            send_cdp(ws, "Page.navigate", {"url": target_url}, msg_id=20)
            time.sleep(2.0)

            # Ensure theme and switch to desired tab
            evaluate_js(ws, f"document.documentElement.setAttribute('data-theme', '{theme}');", msg_id=25)
            evaluate_js(ws, f"switchAdminTab('{tab}');", msg_id=26)
            time.sleep(1.5)

            if post_action:
                evaluate_js(ws, post_action, msg_id=28)
                time.sleep(1.0)

            # Capture screenshot
            shot = send_cdp(ws, "Page.captureScreenshot", {"format": "png"}, msg_id=40)
            img_bytes = base64.b64decode(shot["result"]["data"])

            for out_dir in OUTPUT_DIRS:
                out_path = os.path.join(out_dir, filename)
                with open(out_path, "wb") as f:
                    f.write(img_bytes)

            print(f"Captured: {filename} ({width}x{height}) - Theme: {theme} - Tab: {tab}", flush=True)
            ws.close()

        except Exception as e:
            print(f"Error capturing {filename}: {e}", flush=True)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=2)
            except:
                proc.kill()

if __name__ == "__main__":
    capture_admin_views()
