SELECT task, ROUND(AVG(score_task), 2) AS score_moyen FROM gold.fact_performance_task GROUP BY task ORDER BY score_moyen
