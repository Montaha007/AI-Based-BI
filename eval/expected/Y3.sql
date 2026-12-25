SELECT MAX(CASE WHEN school_pseudo = 'ECOLE_0005' THEN score_total END) AS meilleur_ecole, MAX(score_total) AS meilleur_national FROM gold.fact_performance_equipe
