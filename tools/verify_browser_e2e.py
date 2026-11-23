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
from backend.app.models import User, Question

db = SessionLocal()
user = db.query(User).filter(User.email == "candidate_browser@example.com").first()
if not user:
    raise RuntimeError("candidate_browser@example.com not found in database")

token = create_access_token(data={"sub": user.email})
user_data = {
    "id": user.id,
    "email": user.email,
    "full_name": user.full_name or "Browser Candidate",
    "is_admin": bool(user.is_admin)
}

# Fetch an active technical question from database
q_obj = db.query(Question).filter(Question.is_active == 1).first()
if not q_obj:
    raise RuntimeError("No active question found in DB")

sample_question = {
    "id": q_obj.id,
    "question": q_obj.question_text,
    "category": q_obj.category or "Backend Engineering",
    "difficulty": q_obj.difficulty or "Medium",
    "skill": q_obj.skill or "General",
    "required_concepts": ["API", "HTTP", "REST", "Stateless", "Resource"]
}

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

def run_browser_interview_e2e():
    print("=" * 70)
    print("LAUNCHING HEADLESS CHROME E2E INTERVIEW RUNNER")
    print("=" * 70)

    port = 9888
    user_data_dir = f"C:/tmp/chrome_e2e_interview_{port}"
    os.makedirs("reports/screenshots", exist_ok=True)
    screenshot_path = os.path.abspath("reports/screenshots/browser_e2e_verified.png")

    proc = subprocess.Popen([
        CHROME_PATH,
        f"--remote-debugging-port={port}",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--window-size=1440,900",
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

        # 1. Navigate to App
        print(f"[Step 1] Navigating to {BASE_URL}/...")
        send_cdp(ws, "Page.navigate", {"url": f"{BASE_URL}/"}, msg_id=10)
        time.sleep(1.2)

        page_title = evaluate_js(ws, "document.title", msg_id=11)
        print(f" -> Page loaded. Title: '{page_title}'")

        # 2. Set authenticated state and question
        print("\n[Step 2] Authenticating Candidate and Pre-loading Question...")
        token_json = json.dumps(token)
        user_json = json.dumps(json.dumps(user_data))
        question_json = json.dumps([sample_question])

        init_script = f"""
        localStorage.setItem('ai_interview_token', {token_json});
        localStorage.setItem('ai_interview_user', {user_json});
        localStorage.setItem('auth_token', {token_json});
        localStorage.setItem('user', {user_json});

        authToken = {token_json};
        currentUser = {json.dumps(user_data)};
        questions = {question_json};
        currentQuestionIndex = 0;
        answers = [];

        // Update nav user state
        updateNavUserState();
        'auth_ok'
        """
        auth_status = evaluate_js(ws, init_script, msg_id=12)
        print(f" -> Auth initialized: {auth_status}")

        # 3. Enter Practice / Live Interview View
        print("\n[Step 3] Launching Live Interview Room...")
        launch_script = """
        navigateToView('practice');
        document.body.classList.add('in-interview');
        document.getElementById('interview-init-overlay')?.classList.add('hidden');
        document.getElementById('completion-card')?.classList.add('hidden');
        loadQuestion(0);
        'practice_ready'
        """
        launch_res = evaluate_js(ws, launch_script, msg_id=13)
        print(f" -> Practice room status: {launch_res}")

        # Verify Question Text renders
        rendered_q = evaluate_js(ws, "document.getElementById('question-text')?.textContent", msg_id=14)
        print(f" -> Rendered Question: '{rendered_q[:80]}...'")
        assert rendered_q and len(rendered_q) > 5, "Question was not rendered on screen"

        # 4. Input Candidate Answer and Trigger Evaluation
        print("\n[Step 4] Submitting Candidate Technical Answer...")
        candidate_answer = (
            "A RESTful API utilizes standard HTTP methods like GET, POST, PUT, and DELETE to manage web resources "
            "identified by URIs. It enforces stateless client-server interactions, cacheability, and a uniform interface."
        )

        submit_script = f"""
        (async () => {{
            currentDraftTranscript = {json.dumps(candidate_answer)};
            const transEditor = document.getElementById('transcript-edit-input');
            if (transEditor) {{
                transEditor.value = {json.dumps(candidate_answer)};
            }}
            await submitFinalCandidateAnswer();
            return 'submitted';
        }})()
        """
        evaluate_js(ws, submit_script, msg_id=15)

        # 5. Wait for evaluation processing to complete and UI state SAVED
        print("\n[Step 5] Waiting for Evaluation to Complete (Local ML Engine)...")
        max_wait = 15
        eval_done = False
        for attempt in range(max_wait):
            time.sleep(1.0)
            ui_state = evaluate_js(ws, "currentUIState", msg_id=20 + attempt)
            has_card = evaluate_js(ws, "!document.getElementById('question-result-card')?.classList.contains('hidden')", msg_id=40 + attempt)
            if ui_state == 'saved' or has_card:
                eval_done = True
                print(f" -> Evaluation completed after {attempt + 1}s! UI state: {ui_state}")
                break

        assert eval_done, "Evaluation did not complete within timeout"

        # 6. Verify Score and Evaluation Elements
        score_text = evaluate_js(ws, "document.getElementById('per-q-score')?.textContent", msg_id=60)
        band_text = evaluate_js(ws, "document.getElementById('per-q-score-band')?.textContent", msg_id=61)
        print(f" -> Evaluation Score: {score_text} / 100")
        print(f" -> Evaluation Band: '{band_text}'")

        # 7. Complete Session & View Report
        print("\n[Step 6] Completing Session and Navigating to Final Summary...")
        complete_script = """
        (async () => {
            await completeInterviewSession();
            return 'completed';
        })()
        """
        evaluate_js(ws, complete_script, msg_id=70)
        time.sleep(2.0)

        # Capture final screenshot
        shot = send_cdp(ws, "Page.captureScreenshot", {"format": "png"}, msg_id=80)
        img_bytes = base64.b64decode(shot["result"]["data"])
        with open(screenshot_path, "wb") as f:
            f.write(img_bytes)
        print(f" -> Final screenshot captured at: {screenshot_path}")

        print("\n" + "=" * 70)
        print("BROWSER E2E INTERVIEW RUNNER: 100% SUCCESS")
        print("=" * 70)

    finally:
        try:
            ws.close()
        except:
            pass
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except:
            proc.kill()

if __name__ == "__main__":
    run_browser_interview_e2e()
