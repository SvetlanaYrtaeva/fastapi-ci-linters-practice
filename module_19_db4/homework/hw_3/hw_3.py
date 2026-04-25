import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    s.full_name
FROM
    students s
JOIN
    students_groups sg ON s.group_id = sg.group_id
WHERE
    sg.teacher_id = (
        SELECT
            teacher_id
        FROM
            assignments a
        JOIN assignments_grades ag ON a.assisgnment_id = ag.assisgnment_id
        GROUP BY
            teacher_id
        ORDER BY
            AVG(ag.grade) DESC
        LIMIT 1
    );
"""

cursor.execute(query)
result = cursor.fetchall()

for row in result:
    print(row)

conn.close()