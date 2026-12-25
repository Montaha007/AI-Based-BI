SELECT SUM(CASE WHEN score_total = 0 THEN 1 ELSE 0 END) AS nb_zero, COUNT(score_total) AS nb_avec_total FROM gold.fact_performance_equipe
