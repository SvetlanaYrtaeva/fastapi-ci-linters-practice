import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    AVG(avg_grade) AS avg_grade
FROM (
    SELECT
        a.assisgnment_id,
        AVG(ag.grade) AS avg_grade
    FROM
        assignments a
    JOIN assignments_grades ag ON a.assisgnment_id = ag.assisgnment_id
    WHERE
        a.assignment_text LIKE '%прочитать%' OR a.assignment_text LIKE '%выучить%'
    GROUP BY
        a.assisgnment_id
) AS t;
"""

cursor.execute(query)
result = cursor.fetchone()

print(result)

conn.close()