import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.app.services.resume_parser import parse_resume

palak_path = r"uploads/resumes/user_25_20261111_123234_PALAK.pdf"
result = parse_resume(palak_path, "PALAK.pdf")
print("=== PALAK RESUME PARSED ===")
print("Keys:", result.keys())
print("Skills:", result.get("skills"))
print("Projects:", json.dumps(result.get("projects"), indent=2))
print("Experiences:", json.dumps(result.get("experiences"), indent=2))
print("Raw sections keys:", result.get("raw_sections", {}).keys())
for k, v in result.get("raw_sections", {}).items():
    print(f"--- Section {k} ---")
    print(v[:200])
