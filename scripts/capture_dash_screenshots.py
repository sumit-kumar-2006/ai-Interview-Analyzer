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
user_sumit = db.query(User).filter(User.email == "skgounder50@gmail.com").first()
user_empty = db.query(User).filter(User.email == "leonatha077@gmail.com").first()

sumit_token = create_access_token(data={"sub": user_sumit.email})
sumit_user_data = {
    "id": user_sumit.id,
    "email": user_sumit.email,
    "full_name": user_sumit.full_name or "Sumit Gounder",
    "is_admin": bool(user_sumit.is_admin)
}

empty_token = create_access_token(data={"sub": user_empty.email})
empty_user_data = {
    "id": user_empty.id,
    "email": user_empty.email,
    "full_name": user_empty.full_name or "Leo Natha",
    "is_admin": bool(user_empty.is_admin)
}

OUTPUT_DIRS = [
    r"reports/screenshots",
    r"C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\screenshots"
]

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

def capture(prefix="dash_before"):
    scenarios = [
        # (name, width, height, theme, user_token, user_data)
        ("pop_light_1440", 1440, 1000, "light", sumit_token, sumit_user_data),
        ("pop_dark_1440", 1440, 1000, "dark", sumit_token, sumit_user_data),
        ("pop_light_768", 768, 1024, "light", sumit_token, sumit_user_data),
        ("pop_dark_768", 768, 1024, "dark", sumit_token, sumit_user_data),
        ("pop_light_360", 360, 800, "light", sumit_token, sumit_user_data),
        ("pop_dark_360", 360, 800, "dark", sumit_token, sumit_user_data),
        ("empty_light_1440", 1440, 1000, "light", empty_token, empty_user_data),
        ("empty_dark_1440", 1440, 1000, "dark", empty_token, empty_user_data),
        ("empty_light_768", 768, 1024, "light", empty_token, empty_user_data),
        ("empty_dark_768", 768, 1024, "dark", empty_token, empty_user_data),
        ("empty_light_360", 360, 800, "light", empty_token, empty_user_data),
        ("empty_dark_360", 360, 800, "dark", empty_token, empty_user_data),
    ]

    for i, (name, width, height, theme, token, udata) in enumerate(scenarios):
        port = 9450 + i
        user_data_dir = f"C:/tmp/chrome_dash_{name}_{port}"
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
            time.sleep(1.5)
            resp = urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list")
            tabs = json.loads(resp.read().decode())
            ws = websocket.create_connection(tabs[0]["webSocketDebuggerUrl"])
            send_cdp(ws, "Page.enable", {}, msg_id=1)
            send_cdp(ws, "Network.enable", {}, msg_id=2)
            send_cdp(ws, "Network.setCacheDisabled", {"cacheDisabled": True}, msg_id=3)

            # Navigate to base to establish origin
            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/"}, msg_id=10)
            time.sleep(1.0)

            # Set localStorage
            token_json = json.dumps(token)
            user_json = json.dumps(json.dumps(udata))
            js_setup = f"""
                localStorage.setItem('ai_interview_token', {token_json});
                localStorage.setItem('ai_interview_user', {user_json});
                localStorage.setItem('ai_interview_theme', '{theme}');
                document.documentElement.setAttribute('data-theme', '{theme}');
            """
            evaluate_js(ws, js_setup, msg_id=15)

            # Navigate to /dashboard
            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/dashboard?theme={theme}&_t={int(time.time()*1000)}"}, msg_id=20)
            time.sleep(2.0)

            # Force theme attribute just in case
            evaluate_js(ws, f"document.documentElement.setAttribute('data-theme', '{theme}');", msg_id=25)
            time.sleep(0.5)

            # Capture screenshot
            # Get layout metrics for full height if needed or viewport
            metrics = send_cdp(ws, "Page.getLayoutMetrics", {}, msg_id=30)
            content_size = metrics.get("result", {}).get("contentSize", {})
            full_height = int(content_size.get("height", height))
            full_width = int(content_size.get("width", width))

            # Set viewport to full height to capture entire dashboard
            send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": width,
                "height": full_height,
                "deviceScaleFactor": 1,
                "mobile": (width < 768)
            }, msg_id=35)
            time.sleep(0.5)

            shot = send_cdp(ws, "Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True}, msg_id=40)
            img_bytes = base64.b64decode(shot["result"]["data"])

            filename = f"{prefix}_{name}.png"
            for out_dir in OUTPUT_DIRS:
                out_path = os.path.join(out_dir, filename)
                with open(out_path, "wb") as f:
                    f.write(img_bytes)
            print(f"Captured: {filename} ({width}x{full_height})", flush=True)

            ws.close()
        finally:
            proc.terminate()
            proc.wait()

if __name__ == "__main__":
    prefix = sys.argv[1] if len(sys.argv) > 1 else "dash_before"
    capture(prefix)
