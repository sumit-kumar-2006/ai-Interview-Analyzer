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
        # (id, width, height, theme, state_type, scroll_y)
        ("practice_1440x900_state_a_light", 1440, 900, "light", "state_a", 0),
        ("practice_1440x900_state_a_dark", 1440, 900, "dark", "state_a", 0),
        ("practice_1440x900_state_b_light", 1440, 900, "light", "state_b_high", 0),
        ("practice_1440x900_state_b_dark", 1440, 900, "dark", "state_b_high", 0),
        ("practice_1440x900_state_b_lowscore", 1440, 900, "light", "state_b_low", 0),
        ("practice_1440x900_hallucination_callout", 1440, 900, "light", "hallucination", 0),
        ("practice_1024x768_state_a_light", 1024, 768, "light", "state_a", 0),
        ("practice_1024x768_state_b_dark", 1024, 768, "dark", "state_b_high", 0),
        ("practice_768x1024_state_a_light", 768, 1024, "light", "state_a", 0),
        ("practice_768x1024_state_b_dark", 768, 1024, "dark", "state_b_high", 0),
        ("practice_360x800_state_a_light", 360, 800, "light", "state_a", 0),
        ("practice_360x800_state_b_dark", 360, 800, "dark", "state_b_high", 0),
        ("practice_modal_exit_dialog", 1440, 900, "light", "modal_exit", 0),
        ("practice_modal_end_dialog", 1440, 900, "light", "modal_end", 0),
    ]

    for i, (name, width, height, theme, state_type, scroll_y) in enumerate(scenarios):
        port = 9820 + i
        user_data_dir = f"C:/tmp/chrome_practice_{name}_{port}"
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

            token_json = json.dumps(palak_token)
            user_json = json.dumps(json.dumps(palak_user_data))

            sample_questions = json.dumps([
                {
                    "question": "Explain what a generator function is in JavaScript and how it differs from a normal function.",
                    "category": "Frontend & Web Development",
                    "difficulty": "Medium",
                    "required_concepts": ["Iterator", "Yield", "Generator", "Execution", "State"]
                },
                {
                    "question": "How does the event loop handle asynchronous tasks and microtask queues in Node.js?",
                    "category": "Backend Engineering",
                    "difficulty": "Hard",
                    "required_concepts": ["Event Loop", "Microtask", "Macrotask", "Call Stack"]
                },
                {
                    "question": "Explain the difference between optimistic and pessimistic locking in relational databases.",
                    "category": "Database Architecture",
                    "difficulty": "Medium",
                    "required_concepts": ["Transactions", "Locks", "Concurrency", "Isolation"]
                },
                {
                    "question": "Describe how Kubernetes handles horizontal pod autoscaling and service routing.",
                    "category": "DevOps & Cloud",
                    "difficulty": "Hard",
                    "required_concepts": ["HPA", "Kube-proxy", "ClusterIP", "Metrics Server"]
                },
                {
                    "question": "What is the N+1 query problem and how do you resolve it in modern ORMs?",
                    "category": "System Design",
                    "difficulty": "Medium",
                    "required_concepts": ["Joins", "Prefetch", "ORM", "Batching"]
                }
            ])

            js_setup = f"""
            localStorage.setItem('ai_interview_token', {token_json});
            localStorage.setItem('ai_interview_user', {user_json});
            localStorage.setItem('auth_token', {token_json});
            localStorage.setItem('user', {user_json});
            localStorage.setItem('theme', '{theme}');
            document.documentElement.setAttribute('data-theme', '{theme}');

            authToken = {token_json};
            currentUser = {json.dumps(palak_user_data)};
            questions = {sample_questions};
            currentQuestionIndex = 0;
            currentInterviewConfig = {{
                target_role: "Full Stack Engineer",
                experience_level: "Mid Level",
                difficulty: "Medium",
                category: "Technical Track"
            }};

            // Force activate practice view and focus mode
            document.querySelectorAll('.view-panel').forEach(p => p.classList.remove('active'));
            const practiceView = document.getElementById('view-practice');
            if (practiceView) {{
                practiceView.classList.remove('hidden');
                practiceView.classList.add('active');
            }}
            document.body.classList.add('in-interview');
            document.getElementById('interview-init-overlay')?.classList.add('hidden');
            document.getElementById('completion-card')?.classList.add('hidden');
            
            // Set session timer display
            const sessionTimer = document.getElementById('topbar-session-timer');
            if (sessionTimer) sessionTimer.textContent = '01:17';

            // Set answer timer display
            const ansTimer = document.getElementById('recording-timer');
            if (ansTimer) ansTimer.textContent = '00:03';

            // Populate camera dropdown
            const camDropdown = document.getElementById('interview-camera-dropdown');
            if (camDropdown) {{
                camDropdown.innerHTML = '<option value="default" title="Integrated Webcam (04f2:b6d9)">Laptop Camera</option>';
            }}

            updateProgress();
            """
            evaluate_js(ws, js_setup, msg_id=20)
            time.sleep(0.4)

            # Apply state-specific mock
            if state_type == "state_a":
                evaluate_js(ws, """
                switchUIState(UI_STATES.IDLE);
                document.getElementById('question-card')?.classList.remove('hidden');
                document.getElementById('question-result-card')?.classList.add('hidden');
                document.getElementById('live-answer-input').value = "A generator function is a special type of function that can be paused and resumed during execution using the yield keyword. Unlike regular functions that run to completion, generators return an iterator.";
                document.getElementById('ltp-word-count').textContent = "32 words";
                """, msg_id=30)
            elif state_type == "state_b_high":
                eval_data = json.dumps({
                    "question": "Explain what a generator function is in JavaScript and how it differs from a normal function.",
                    "final_score": 88,
                    "relevance_score": 94,
                    "transcript": "A generator function in JavaScript is defined with an asterisk after the function keyword and uses the yield keyword to pause execution. When invoked, it returns an iterator object instead of immediately executing all code. Calling next() resumes execution up to the subsequent yield expression, yielding an object with value and done properties. This allows lazy evaluation and infinite sequences with minimal memory overhead.",
                    "correct_concepts": ["Iterator", "Yield", "Generator", "Execution", "State"],
                    "missing_concepts": ["GeneratorFunction constructor", "return() method"],
                    "incorrect_claims": [],
                    "explanation": "Excellent explanation of generator functions. Correctly identified syntax, yield mechanics, iterator protocols, and practical memory benefits for streaming or lazy data generation.",
                    "strengths": [
                        "Accurately articulated the yield keyword and pause/resume execution semantics.",
                        "Identified the {value, done} iterator protocol object structure."
                    ],
                    "weaknesses": [
                        "Could briefly mention generator return() and throw() termination methods."
                    ],
                    "speech_analysis": {
                        "words_per_minute": 134,
                        "filler_word_count": 1,
                        "fluency_score": 93
                    }
                })
                evaluate_js(ws, f"""
                switchUIState(UI_STATES.SAVED);
                displayPerQuestionResultCard({eval_data});
                """, msg_id=31)
            elif state_type == "state_b_low":
                eval_data_low = json.dumps({
                    "question": "Explain what a generator function is in JavaScript and how it differs from a normal function.",
                    "final_score": 2,
                    "relevance_score": 9,
                    "transcript": "Uh, I think it is like a normal function in C++ or something.",
                    "correct_concepts": [],
                    "missing_concepts": ["Iterator", "Yield", "Generator", "appli", "onto"],
                    "incorrect_claims": ["Stated generator is identical to standard synchronous C++ subroutines"],
                    "explanation": "Answer lacked necessary technical depth. Did not describe pause-and-resume semantics, iterators, or the yield keyword.",
                    "strengths": [
                        "Engaged with question prompt.",
                        "Direct prompt relevance: 9%"
                    ],
                    "weaknesses": [
                        "Missing fundamental explanation of generator syntax and iterator protocols."
                    ],
                    "speech_analysis": {
                        "words_per_minute": 98,
                        "filler_word_count": 3,
                        "fluency_score": 52
                    }
                })
                evaluate_js(ws, f"""
                switchUIState(UI_STATES.SAVED);
                displayPerQuestionResultCard({eval_data_low});
                """, msg_id=32)
            elif state_type == "hallucination":
                eval_data_hallucination = json.dumps({
                    "question": "Explain what a generator function is in JavaScript and how it differs from a normal function.",
                    "final_score": 0,
                    "relevance_score": 0,
                    "transcript": "Codilla Codilla Codilla Codilla",
                    "correct_concepts": [],
                    "missing_concepts": ["Iterator", "Yield", "Generator"],
                    "incorrect_claims": ["Repetitive audio hallucination without substantive technical statements"],
                    "explanation": "No technical explanation detected due to repetitive audio capture.",
                    "strengths": [],
                    "weaknesses": ["Unclear audio capture."],
                    "speech_analysis": {
                        "words_per_minute": 0,
                        "filler_word_count": 0,
                        "fluency_score": 0
                    }
                })
                evaluate_js(ws, f"""
                switchUIState(UI_STATES.SAVED);
                displayPerQuestionResultCard({eval_data_hallucination});
                """, msg_id=33)
            elif state_type == "modal_exit":
                evaluate_js(ws, """
                switchUIState(UI_STATES.IDLE);
                document.getElementById('interview-exit-modal').classList.remove('hidden');
                """, msg_id=34)
            elif state_type == "modal_end":
                evaluate_js(ws, """
                switchUIState(UI_STATES.IDLE);
                document.getElementById('interview-end-modal').classList.remove('hidden');
                """, msg_id=35)

            if scroll_y > 0:
                evaluate_js(ws, f"window.scrollTo(0, {scroll_y})", msg_id=40)

            time.sleep(0.5)

            # Capture screenshot
            shot_res = send_cdp(ws, "Page.captureScreenshot", {"format": "png", "quality": 100}, msg_id=50)
            img_b64 = shot_res.get("result", {}).get("data")
            if img_b64:
                img_bytes = base64.b64decode(img_b64)
                for out_dir in OUTPUT_DIRS:
                    file_path = os.path.join(out_dir, f"{name}.png")
                    with open(file_path, "wb") as f:
                        f.write(img_bytes)
                print(f"Captured {name}.png ({len(img_bytes)} bytes)")
            else:
                print(f"Failed to capture {name}")

            ws.close()
        except Exception as e:
            print(f"Error on {name}: {e}")
        finally:
            proc.kill()
            time.sleep(0.4)

if __name__ == "__main__":
    capture_scenarios()
