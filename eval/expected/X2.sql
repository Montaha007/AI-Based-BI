SELECT COUNT(*) AS nb_etablissements
FROM (SELECT school_pseudo FROM gold.fact_performance_equipe GROUP BY school_pseudo HAVING COUNT(DISTINCT id_equipe) >= 10) s
