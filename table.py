import sqlite3

conn = sqlite3.connect("database.db")  # same name as in app.py
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    roll INTEGER PRIMARY KEY,
    name TEXT,
    student_class TEXT,
    email TEXT,
    phone TEXT
)
""")

conn.commit()
conn.close()

print("Students table created successfully!")
