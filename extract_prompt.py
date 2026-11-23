import json

path = r"C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.system_generated\logs\transcript_full.jsonl"
with open(path, "r", encoding="utf-8") as f:
    user_inputs = []
    for line in f:
        if '"type": "USER_INPUT"' in line or '"type":"USER_INPUT"' in line:
            obj = json.loads(line)
            user_inputs.append(obj)

print("Found user inputs:", len(user_inputs))
if user_inputs:
    last = user_inputs[-1]
    with open("d:/AI-Interview-Analyzer/last_user_prompt.txt", "w", encoding="utf-8") as out:
        out.write(last["content"])
    print("Wrote last prompt. Length:", len(last["content"]))
