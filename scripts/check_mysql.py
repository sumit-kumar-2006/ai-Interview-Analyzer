import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "ai_interview_analyzer")

for port in [3306, 3307]:
    try:
        conn = pymysql.connect(host=DB_HOST, port=port, user=DB_USER, password=DB_PASSWORD, database=DB_NAME)
        cursor = conn.cursor()
        print(f"Connected on port {port}")
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        print("Tables:", tables)
        for (tname,) in tables:
            cursor.execute(f"SELECT * FROM `{tname}`;")
            rows = cursor.fetchall()
            for r in rows:
                r_str = str(r)
                if 'kanaiya' in r_str.lower() or 'khatri' in r_str.lower() or 'sumit' in r_str.lower():
                    print(f"Table {tname}: {r_str[:200]}")
        conn.close()
        break
    except Exception as e:
        print(f"Port {port} error: {e}")
