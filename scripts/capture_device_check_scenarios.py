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
        # (id, width, height, theme, scroll_y, custom_state)
        ("device_check_1440x900_light", 1440, 900, "light", 0, "ready"),
        ("device_check_1440x900_dark", 1440, 900, "dark", 0, "ready"),
        ("device_check_1024x768_light", 1024, 768, "light", 0, "ready"),
        ("device_check_1024x768_dark", 1024, 768, "dark", 0, "ready"),
        ("device_check_768x1024_light", 768, 1024, "light", 150, "ready"),
        ("device_check_768x1024_dark", 768, 1024, "dark", 150, "ready"),
        ("device_check_360x800_light", 360, 800, "light", 200, "ready"),
        ("device_check_360x800_dark", 360, 800, "dark", 200, "ready"),
        ("device_check_1440x900_error_state", 1440, 900, "light", 0, "error"),
    ]

    for i, (name, width, height, theme, scroll_y, custom_state) in enumerate(scenarios):
        port = 9700 + i
        user_data_dir = f"C:/tmp/chrome_dc_{name}_{port}"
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
            custom_config = json.dumps({
                "target_role": "Backend Developer",
                "experience_level": "Mid Level",
                "interview_type": "Mixed Interview",
                "difficulty": "Medium",
                "question_count": 5,
                "mode": "Video Interview"
            })
            js_setup = f"""
                localStorage.setItem('ai_interview_token', {token_json});
                localStorage.setItem('ai_interview_user', {user_json});
                localStorage.setItem('ai_interview_theme', '{theme}');
                localStorage.setItem('AI_INTERVIEW_CONFIG', {json.dumps(custom_config)});
                document.documentElement.setAttribute('data-theme', '{theme}');
            """
            evaluate_js(ws, js_setup, msg_id=15)

            send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/start-interview?theme={theme}&_t={int(time.time()*1000)}"}, msg_id=20)
            time.sleep(1.8)

            evaluate_js(ws, f"""
                document.documentElement.setAttribute('data-theme', '{theme}');
                if (window.navigateToView) window.navigateToView('device-check');
            """, msg_id=25)
            time.sleep(1.0)

            send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": (width < 768)
            }, msg_id=30)
            time.sleep(0.4)

            # If simulating error state or simulated audio level
            if custom_state == "error":
                evaluate_js(ws, """
                    isCameraReady = false;
                    isMicReady = true;
                    const camPill = document.getElementById('cam-status-pill');
                    if (camPill) {
                        camPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Camera blocked</span>';
                        camPill.className = 'status-badge-pill pill-error';
                    }
                    const camLiveChip = document.getElementById('cam-live-chip');
                    if (camLiveChip) camLiveChip.classList.add('hidden');
                    updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'fail', 'Camera access blocked', 'Camera access blocked. Allow it in your browser’s site settings.');
                    evaluateDeviceCheckReadiness();
                """, msg_id=35)
                time.sleep(0.4)
            elif custom_state == "ready":
                # Ensure visual active state for preview
                evaluate_js(ws, """
                    isCameraReady = true;
                    isMicReady = true;
                    const camPill = document.getElementById('cam-status-pill');
                    if (camPill) {
                        camPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Camera active</span>';
                        camPill.className = 'status-badge-pill pill-active';
                    }
                    const micPill = document.getElementById('mic-status-pill');
                    if (micPill) {
                        micPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Microphone active</span>';
                        micPill.className = 'status-badge-pill pill-active';
                    }
                    const camLiveChip = document.getElementById('cam-live-chip');
                    if (camLiveChip) camLiveChip.classList.remove('hidden');
                    updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'pass', 'Active & streaming');
                    updateChecklistItem('chk-mic-icon', 'chk-mic-state', 'chk-mic-hint', 'pass', 'Input detected');
                    updateChecklistItem('chk-perm-icon', 'chk-perm-state', 'chk-perm-hint', 'pass', 'WebRTC supported');
                    updateChecklistItem('chk-config-icon', 'chk-config-state', 'chk-config-hint', 'pass', 'Configured');
                    evaluateDeviceCheckReadiness();

                    // Animate a few segments on meter for visual demonstration
                    const track = document.getElementById('mic-segmented-track');
                    if (track && track.children.length === 24) {
                        for (let s = 0; s < 24; s++) {
                            const seg = track.children[s];
                            let lvl = 'level-normal';
                            if (s >= 21) lvl = 'level-danger';
                            else if (s >= 16) lvl = 'level-warning';
                            if (s < 14) seg.className = `audio-meter-segment active ${lvl}`;
                            else seg.className = 'audio-meter-segment';
                        }
                        const pctLabel = document.getElementById('mic-level-pct');
                        if (pctLabel) pctLabel.textContent = '58%';
                        const actMeta = document.getElementById('mic-activity-label');
                        const actText = document.getElementById('mic-status-text');
                        if (actMeta && actText) {
                            actText.textContent = 'Audio detected';
                            actMeta.className = 'mic-status-meta detected';
                        }
                    }
                """, msg_id=36)
                time.sleep(0.4)

            if scroll_y > 0:
                evaluate_js(ws, f"window.scrollTo(0, {scroll_y});", msg_id=37)
                time.sleep(0.3)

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
