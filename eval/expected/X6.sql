SELECT d.sr_category, ROUND(AVG(f.score), 2) AS score_moyen
FROM gold.fact_competence f JOIN gold.dim_competence d ON d.competence_id = f.competence_id
GROUP BY d.sr_category ORDER BY score_moyen DESC
