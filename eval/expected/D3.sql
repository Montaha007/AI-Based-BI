WITH t AS (SELECT type_etablissement FROM gold.dim_etablissement WHERE school_pseudo = 'ECOLE_0005')
SELECT ROUND(AVG(CASE WHEN f.school_pseudo = 'ECOLE_0005' THEN f.score_total END), 2) AS score_ecole,
       ROUND(AVG(f.score_total), 2) AS score_meme_type
FROM gold.fact_performance_equipe f JOIN gold.dim_etablissement e ON e.school_pseudo = f.school_pseudo
WHERE e.type_etablissement = (SELECT type_etablissement FROM t)
