WITH nat AS (SELECT AVG(score_total) AS v FROM gold.fact_performance_equipe),
     s AS (SELECT school_pseudo, AVG(score_total) AS v FROM gold.fact_performance_equipe GROUP BY school_pseudo)
SELECT COUNT(*) AS nb_etab_a_accompagner FROM s, nat WHERE s.v < 0.85 * nat.v
