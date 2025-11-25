# init_db.py
import sqlite3
from pathlib import Path

DB_PATH = Path('data/contacts.db')
DB_PATH.parent.mkdir(exist_ok=True)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    service TEXT NOT NULL,
    preferred_date TEXT,
    message TEXT
)
''')

conn.commit()
conn.close()
print("Database initialized with contacts table.")
