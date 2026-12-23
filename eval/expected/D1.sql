WITH nat AS (SELECT AVG(score_total) AS v FROM gold.fact_performance_equipe)
SELECT ROUND(AVG(f.score_total), 2) AS score_ecole,
       ROUND(AVG(f.score_total) - MAX(nat.v), 2) AS ecart
FROM gold.fact_performance_equipe f, nat WHERE f.school_pseudo = 'ECOLE_0005'
