SELECT e.region, ROUND(AVG(f.score_total), 2) AS score_moyen_equipe
FROM gold.fact_performance_equipe f JOIN gold.dim_etablissement e ON e.school_pseudo = f.school_pseudo
GROUP BY e.region ORDER BY score_moyen_equipe DESC
