import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "ai_interview_analyzer")

conn = pymysql.connect(host=DB_HOST, port=3307, user=DB_USER, password=DB_PASSWORD, database=DB_NAME)
cursor = conn.cursor()

cursor.execute("SELECT id, user_id, overall_score, duration_seconds, duration, technical_score, communication_score, created_at, completed_at FROM interviews;")
rows = cursor.fetchall()
print(f"Total interviews: {len(rows)}")
for r in rows:
    print(r)

cursor.execute("SELECT id, interview_id, relevance_score, communication_score, final_score, concept_coverage FROM question_results;")
qrows = cursor.fetchall()
print(f"Total question_results: {len(qrows)}")
for qr in qrows:
    print(qr)

conn.close()
