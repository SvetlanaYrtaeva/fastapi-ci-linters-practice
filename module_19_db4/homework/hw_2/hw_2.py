import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    s.full_name,
    AVG(ag.grade) AS avg_grade
FROM
    students s
JOIN
    assignments_grades ag ON s.student_id = ag.student_id
GROUP BY
    s.student_id, s.full_name
ORDER BY
    avg_grade DESC
LIMIT 10;
"""

cursor.execute(query)
result = cursor.fetchall()

for row in result:
    print(row)

conn.close()