import sqlite3

conn = sqlite3.connect('database/interview_analyzer.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables:", tables)

for (tname,) in tables:
    try:
        cursor.execute(f"PRAGMA table_info({tname});")
        cols = [c[1] for c in cursor.fetchall()]
        cursor.execute(f"SELECT * FROM {tname};")
        rows = cursor.fetchall()
        for r in rows:
            r_str = str(r)
            if 'kanaiya' in r_str.lower() or 'khatri' in r_str.lower() or 'sumit' in r_str.lower():
                print(f"Table {tname}: matched row with cols {cols}: {r}")
    except Exception as e:
        print(f"Error reading {tname}: {e}")

conn.close()
