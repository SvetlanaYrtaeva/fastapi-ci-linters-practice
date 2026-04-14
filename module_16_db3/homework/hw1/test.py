
import sqlite3
with open('create_schema.sql', 'r') as f:
    with sqlite3.connect('test.db') as conn:
        conn.executescript(f.read())
print("Работает!")