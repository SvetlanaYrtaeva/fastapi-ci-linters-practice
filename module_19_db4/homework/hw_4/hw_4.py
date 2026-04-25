import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    group_id,
    AVG(late_count) AS avg_late_count,
    MAX(late_count) AS max_late_count,
    MIN(late_count) AS min_late_count
FROM (
    SELECT
        s.group_id,
        s.student_id,
        COUNT(
            CASE
                WHEN ag.date > a.due_date THEN 1
            END
        ) AS late_count
    FROM
        students s
    JOIN
        assignments_grades ag ON s.student_id = ag.student_id
    JOIN
        assignments a ON ag.assisgnment_id = a.assisgnment_id
    GROUP BY
        s.group_id, s.student_id
) AS student_late
GROUP BY
    group_id;
"""

cursor.execute(query)
result = cursor.fetchall()

for row in result:
    print(row)

conn.close()