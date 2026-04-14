SELECT name
FROM Ships
WHERE name IN (
    SELECT class
    FROM Classes
)
UNION
SELECT ship
FROM Outcomes
WHERE ship IN (
    SELECT class
    FROM Classes
);