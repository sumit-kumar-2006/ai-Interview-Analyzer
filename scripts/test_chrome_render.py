import subprocess
import os

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

test_html = """<!DOCTYPE html>
<html>
<head>
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: white; margin: 0; padding: 40px; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
  .card { background: linear-gradient(135deg, #1e293b, #0f172a); border: 1px solid #38bdf8; border-radius: 16px; padding: 30px; box-shadow: 0 20px 40px rgba(0,0,0,0.5); width: 800px; text-align: center; }
  h1 { color: #38bdf8; margin: 0 0 10px 0; font-size: 28px; }
  p { color: #94a3b8; font-size: 16px; }
  .badge { display: inline-block; background: #0284c7; color: white; padding: 6px 16px; border-radius: 20px; font-weight: bold; margin-top: 15px; }
</style>
</head>
<body>
  <div class="card">
    <h1>AI INTERVIEW ANALYZER</h1>
    <p>Automated Multimodal Technical Interview Evaluation & Scoring System</p>
    <div class="badge">Enterprise Verified Architecture</div>
  </div>
</body>
</html>
"""

with open("docs/diagrams/test.html", "w", encoding="utf-8") as f:
    f.write(test_html)

out_png = os.path.abspath("docs/diagrams/test.png")
html_url = "file:///" + os.path.abspath("docs/diagrams/test.html").replace("\\", "/")

cmd = [
    chrome_path,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--force-device-scale-factor=2",
    f"--screenshot={out_png}",
    "--window-size=1200,600",
    html_url
]

res = subprocess.run(cmd, capture_output=True, text=True)
print("Return code:", res.returncode)
print("Output PNG exists:", os.path.exists(out_png))
if os.path.exists(out_png):
    print("PNG size:", os.path.getsize(out_png))
