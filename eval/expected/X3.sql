SELECT f.task, ROUND(SUM(f.score_task) / SUM(t.points_max), 4) AS taux_reussite
FROM gold.fact_performance_task f JOIN gold.dim_task t ON t.task = f.task
WHERE f.school_pseudo = 'ECOLE_0005' GROUP BY f.task ORDER BY taux_reussite ASC LIMIT 3
