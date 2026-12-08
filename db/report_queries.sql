
SELECT m.code, m.name, COUNT(a.id) AS anomaly_count
FROM dbo.machine m
LEFT JOIN dbo.anomaly a ON m.id = a.machine_id
GROUP BY m.code, m.name
ORDER BY anomaly_count DESC;


SELECT TOP 10 a.ts, m.code, m.name, a.type, a.value, a.severity
FROM dbo.anomaly a
JOIN dbo.machine m ON a.machine_id = m.id
ORDER BY a.ts DESC;


SELECT m.code, a.type, a.value, a.ts
FROM dbo.anomaly a
JOIN dbo.machine m ON a.machine_id = m.id
WHERE a.ts >= DATEADD(day, -1, GETDATE());