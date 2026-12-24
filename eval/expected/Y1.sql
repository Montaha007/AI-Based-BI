SELECT COUNT(*) AS nb FROM (SELECT school_pseudo, AVG(score_total) AS m FROM gold.fact_performance_equipe GROUP BY school_pseudo) s WHERE m > 130
