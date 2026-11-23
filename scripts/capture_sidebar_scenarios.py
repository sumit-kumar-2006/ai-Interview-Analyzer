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
user_palak = db.query(User).filter(User.email == "skgounder55@gmail.com").first()

palak_token = create_access_token(data={"sub": user_palak.email})
palak_user_data = {
    "id": user_palak.id,
    "email": user_palak.email,
    "full_name": user_palak.full_name or "Sumit Gounder",
    "is_admin": bool(user_palak.is_admin)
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

def capture_scenarios():
    scenarios = [
        # (id, width, height, theme, scroll_y, action)
        ("sidebar_1440x900_light_scrolled", 1440, 900, "light", 450, None),
        ("sidebar_1440x900_dark_scrolled", 1440, 900, "dark", 450, None),
        ("sidebar_1280x720_light_scrolled", 1280, 720, "light", 400, None),
        ("sidebar_1280x720_dark_scrolled", 1280, 720, "dark", 400, None),
        ("sidebar_1024x768_light_scrolled", 1024, 768, "light", 400, None),
        ("sidebar_1024x768_dark_scrolled", 1024, 768, "dark", 400, None),
        ("sidebar_768x1024_light_bottombar", 768, 1024, "light", 400, None),
        ("sidebar_768x1024_dark_bottombar", 768, 1024, "dark", 400, None),
        ("sidebar_360x800_light_bottombar", 360, 800, "light", 350, None),
        ("sidebar_360x800_dark_bottombar", 360, 800, "dark", 350, None),
        ("sidebar_360x800_light_sheet_open", 360, 800, "light", 350, "open_sheet"),
        ("sidebar_360x800_dark_sheet_open", 360, 800, "dark", 350, "open_sheet"),
    ]

    for i, (name, width, height, theme, scroll_y, action) in enumerate(scenarios):
        port = 9620 + i
        user_data_dir = f"C:/tmp/chrome_sidebar_{name}_{port}"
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

            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/"}, msg_id=10)
            time.sleep(0.8)

            token_json = json.dumps(palak_token)
            user_json = json.dumps(json.dumps(palak_user_data))
            js_setup = f"""
                localStorage.setItem('ai_interview_token', {token_json});
                localStorage.setItem('ai_interview_user', {user_json});
                localStorage.setItem('ai_interview_theme', '{theme}');
                document.documentElement.setAttribute('data-theme', '{theme}');
            """
            evaluate_js(ws, js_setup, msg_id=15)

            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/start-interview?theme={theme}&_t={int(time.time()*1000)}"}, msg_id=20)
            time.sleep(1.8)

            evaluate_js(ws, f"""
                document.documentElement.setAttribute('data-theme', '{theme}');
                if (window.navigateToView) window.navigateToView('interview-setup');
                if (window.updateSetupSummary) window.updateSetupSummary();
            """, msg_id=25)
            time.sleep(0.8)

            send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": (width < 768)
            }, msg_id=30)
            time.sleep(0.4)

            # Scroll viewport to scroll_y
            if scroll_y > 0:
                evaluate_js(ws, f"window.scrollTo(0, {scroll_y});", msg_id=32)
                time.sleep(0.4)

            # Inspect sidebar geometry and scrollbar status on desktop
            if width >= 1024:
                metrics_info = evaluate_js(ws, """
                    (() => {
                        const card = document.querySelector('.summary-sticky-card');
                        const body = document.querySelector('.ssc-collapsible-content');
                        const footer = document.querySelector('.ssc-action-footer');
                        const btn = document.getElementById('btn-continue-device-check');
                        if (!card) return 'No card found';
                        const cardRect = card.getBoundingClientRect();
                        const btnRect = btn ? btn.getBoundingClientRect() : null;
                        return {
                            cardTop: cardRect.top,
                            cardBottom: cardRect.bottom,
                            cardHeight: cardRect.height,
                            bodyScrollHeight: body ? body.scrollHeight : 0,
                            bodyClientHeight: body ? body.clientHeight : 0,
                            hasInnerScrollbar: body ? (body.scrollHeight > body.clientHeight) : false,
                            btnVisible: btnRect ? (btnRect.bottom <= window.innerHeight && btnRect.top >= 0) : false
                        };
                    })()
                """, msg_id=33)
                print(f"[{name}] Desktop Metrics: {metrics_info}", flush=True)

            if action == "open_sheet":
                evaluate_js(ws, "if (window.openSummaryBottomSheet) window.openSummaryBottomSheet();", msg_id=36)
                time.sleep(0.5)

            # Viewport screenshot
            shot = send_cdp(ws, "Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False}, msg_id=40)
            img_bytes = base64.b64decode(shot["result"]["data"])

            filename = f"{name}.png"
            for out_dir in OUTPUT_DIRS:
                out_path = os.path.join(out_dir, filename)
                with open(out_path, "wb") as f:
                    f.write(img_bytes)
            print(f"Captured: {filename} ({width}x{height})", flush=True)

            ws.close()
        finally:
            proc.terminate()
            proc.wait()

if __name__ == "__main__":
    capture_scenarios()
