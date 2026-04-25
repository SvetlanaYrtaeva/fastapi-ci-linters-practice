import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parents[2] / "homework.db"
conn = sqlite3.connect(str(db_path))
cursor = conn.cursor()

query = """
SELECT
    g.group_id,
    COUNT(DISTINCT s.student_id) AS students_count,
    ROUND(AVG(student_stats.avg_grade), 2) AS avg_grade,
    SUM(CASE WHEN student_stats.failed_count = 0 THEN 1 ELSE 0 END) AS not_passed_count,
    SUM(student_stats.late_count) AS late_count,
    ROUND(AVG(student_stats.attempts_count), 2) AS repeat_attempts_count
FROM
    students_groups g
JOIN students s ON s.group_id = g.group_id
JOIN (
    SELECT
        s.student_id,
        s.group_id,
        AVG(ag.grade) AS avg_grade,
        SUM(CASE WHEN ag.grade < 60 THEN 1 ELSE 0 END) AS failed_count,
        SUM(CASE WHEN ag.date > a.due_date THEN 1 ELSE 0 END) AS late_count,
        COUNT(*) - COUNT(DISTINCT ag.assisgnment_id) AS attempts_count
    FROM
        students s
    JOIN assignments_grades ag ON s.student_id = ag.student_id
    JOIN assignments a ON ag.assisgnment_id = a.assisgnment_id
    GROUP BY
        s.student_id, s.group_id
) AS student_stats ON s.student_id = student_stats.student_id
GROUP BY
    g.group_id
ORDER BY
    g.group_id;
"""

cursor.execute(query)
result = cursor.fetchall()

for row in result:
    print(row)

conn.close()