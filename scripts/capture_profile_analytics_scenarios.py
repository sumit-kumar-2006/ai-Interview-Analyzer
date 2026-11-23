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
user_cand = db.query(User).filter(User.email == "skgounder55@gmail.com").first()

cand_token = create_access_token(data={"sub": user_cand.email})
cand_user_data = {
    "id": user_cand.id,
    "email": user_cand.email,
    "full_name": user_cand.full_name or "Sumit Gounder",
    "is_admin": bool(user_cand.is_admin)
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
        # (id, width, height, theme, view_type, scroll_y)
        ("profile_1440x900_light", 1440, 900, "light", "profile", 0),
        ("profile_1440x900_dark", 1440, 900, "dark", "profile", 0),
        ("profile_1024x768_light", 1024, 768, "light", "profile", 0),
        ("profile_768x1024_dark", 768, 1024, "dark", "profile", 0),
        ("profile_360x800_light", 360, 800, "light", "profile", 0),
        ("profile_modal_remove_resume", 1440, 900, "light", "profile_modal", 0),
        ("analytics_1440x900_light", 1440, 900, "light", "analytics", 0),
        ("analytics_1440x900_dark", 1440, 900, "dark", "analytics", 0),
        ("analytics_1024x768_dark", 1024, 768, "dark", "analytics", 0),
        ("analytics_768x1024_light", 768, 1024, "light", "analytics", 0),
        ("analytics_360x800_dark", 360, 800, "dark", "analytics", 0),
        ("analytics_1440x900_empty_state", 1440, 900, "light", "analytics_empty", 0),
    ]

    for i, (name, width, height, theme, view_type, scroll_y) in enumerate(scenarios):
        port = 9840 + i
        user_data_dir = f"C:/tmp/chrome_prof_{name}_{port}"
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
            time.sleep(0.9)

            token_json = json.dumps(cand_token)
            user_json = json.dumps(json.dumps(cand_user_data))

            setup_script = f"""
            (() => {{
                localStorage.setItem('ai_interview_token', {token_json});
                localStorage.setItem('ai_interview_user', {user_json});
                localStorage.setItem('theme', '{theme}');
                document.documentElement.setAttribute('data-theme', '{theme}');
                if (typeof authToken !== 'undefined') authToken = {token_json};
                if (typeof currentUser !== 'undefined') currentUser = JSON.parse({user_json});
            }})();
            """
            evaluate_js(ws, setup_script, msg_id=20)

            if "profile" in view_type:
                view_init_script = """
                (async () => {
                    await navigateToView('profile');
                    if (typeof initProfilePage === 'function') await initProfilePage();
                })();
                """
                evaluate_js(ws, view_init_script, msg_id=30)
                time.sleep(0.8)

                if view_type == "profile_modal":
                    modal_script = """
                    (() => {
                        const modal = document.getElementById('resume-remove-modal');
                        if (modal) modal.classList.remove('hidden');
                    })();
                    """
                    evaluate_js(ws, modal_script, msg_id=35)
                    time.sleep(0.3)

            elif "analytics" in view_type:
                if view_type == "analytics_empty":
                    empty_analytics_script = """
                    (async () => {
                        await navigateToView('analytics');
                        if (typeof renderProfilePageData === 'function') {
                            renderProfilePageData({
                                profile: {
                                    name: 'Sumit Gounder',
                                    education: 'Bachelor of Computer Applications (BCA) · Expected 2026',
                                    college: 'Navgujarat BCA',
                                    target_role: 'Java / Backend Developer',
                                    experience_type: 'Mid Level',
                                    avatar_url: null
                                },
                                stats: {
                                    joined_date: 'Oct 2026',
                                    total_interviews: 0,
                                    total_practice_time: '0m',
                                    total_seconds: 0,
                                    overall_score: 0.0,
                                    avg_score: 0.0,
                                    best_score: 0.0,
                                    latest_score: 0.0
                                },
                                performance: {
                                    answer_quality: 0.0,
                                    communication: 0.0,
                                    visual_presence: 0.0,
                                    question_performance: 0.0,
                                    confidence: 0.0
                                },
                                skills: [],
                                trend_chart: { labels: [], your_scores: [], avg_scores: [] },
                                insights: [],
                                recommendations: [
                                    "Start with an Easy or Medium interview in your target role to establish a baseline score.",
                                    "Speak clearly into your microphone and articulate your architectural thought process.",
                                    "Review key data structures, algorithms, and system design patterns for your domain."
                                ],
                                interviews: []
                            });
                        }
                    })();
                    """
                    evaluate_js(ws, empty_analytics_script, msg_id=40)
                else:
                    normal_analytics_script = """
                    (async () => {
                        await navigateToView('analytics');
                        if (typeof initProfileAnalyticsPage === 'function') await initProfileAnalyticsPage(30);
                    })();
                    """
                    evaluate_js(ws, normal_analytics_script, msg_id=40)
                time.sleep(1.0)

            send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": (width <= 480)
            }, msg_id=50)

            # Capture screenshot
            shot_res = send_cdp(ws, "Page.captureScreenshot", {"format": "png", "captureBeyondViewport": False}, msg_id=60)
            img_b64 = shot_res.get("result", {}).get("data")
            if img_b64:
                img_bytes = base64.b64decode(img_b64)
                for out_dir in OUTPUT_DIRS:
                    dest_file = os.path.join(out_dir, f"{name}.png")
                    with open(dest_file, "wb") as f:
                        f.write(img_bytes)
                print(f"[{i+1}/{len(scenarios)}] Captured: {name}.png ({width}x{height}, theme={theme})")
            else:
                print(f"[{i+1}/{len(scenarios)}] FAILED: {name}.png (No image data returned)")

            ws.close()
        except Exception as e:
            print(f"Error capturing {name}: {e}")
        finally:
            proc.kill()
            try:
                proc.wait(timeout=2)
            except Exception:
                pass

if __name__ == "__main__":
    capture_scenarios()
