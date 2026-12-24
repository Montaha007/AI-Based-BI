SELECT task, ROUND(AVG(CASE WHEN score_task = 0 THEN 1.0 ELSE 0 END), 4) AS part_zero
FROM gold.fact_performance_task GROUP BY task ORDER BY part_zero DESC LIMIT 5
