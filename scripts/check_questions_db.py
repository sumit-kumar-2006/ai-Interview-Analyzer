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

cursor.execute("SELECT count(*) FROM questions;")
total_q = cursor.fetchone()[0]

cursor.execute("SELECT count(*) FROM questions WHERE is_active = 1;")
active_q = cursor.fetchone()[0]

cursor.execute("SELECT difficulty, count(*) FROM questions GROUP BY difficulty;")
diff_counts = cursor.fetchall()

cursor.execute("SELECT category, count(*) FROM questions GROUP BY category LIMIT 10;")
cat_counts = cursor.fetchall()

cursor.execute("SELECT target_role, count(*) FROM questions GROUP BY target_role LIMIT 10;")
role_counts = cursor.fetchall()

cursor.execute("SELECT count(*) FROM questions WHERE ideal_answer IS NOT NULL AND TRIM(ideal_answer) != '';")
ideal_counts = cursor.fetchone()[0]

print(f"Total questions in DB: {total_q}")
print(f"Active questions in DB: {active_q}")
print(f"Questions by difficulty: {diff_counts}")
print(f"Questions with non-empty ideal_answer: {ideal_counts}")
print(f"Top categories: {cat_counts}")
print(f"Top roles: {role_counts}")

conn.close()
