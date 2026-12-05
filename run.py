"""
Single-command launcher for AI Interview Analyzer (Backend API + Frontend UI).
Usage:
    .\\venv\\Scripts\\python.exe run.py
"""

import os
import sys
import uvicorn

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "8000"))
    print(f"Starting AI Interview Analyzer at http://{host}:{port} ...")
    print(f"Admin Control Panel: http://{host}:{port}/admin")
    uvicorn.run("backend.app.main:app", host=host, port=port, reload=False)
