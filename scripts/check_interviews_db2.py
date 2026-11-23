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

cursor.execute("DESCRIBE interviews;")
print("Interviews cols:", [c[0] for c in cursor.fetchall()])

cursor.execute("SELECT id, user_id, overall_score, duration_seconds, technical_score, communication_score, created_at, completed_at FROM interviews;")
for r in cursor.fetchall():
    print("Interview:", r)

conn.close()
