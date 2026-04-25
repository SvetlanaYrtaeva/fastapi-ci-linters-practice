import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
print(db_path)
print(db_path.exists())

conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    t.full_name
FROM
    teachers t
JOIN
    assignments a ON t.teacher_id = a.teacher_id
JOIN
    assignments_grades g ON a.assisgnment_id = g.assisgnment_id
GROUP BY
    t.teacher_id, t.full_name
ORDER BY
    AVG(g.grade) ASC
LIMIT 1;
"""

cursor.execute(query)
result = cursor.fetchone()
print(result)

conn.close()