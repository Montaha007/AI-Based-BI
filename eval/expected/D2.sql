SELECT d.ct
FROM gold.fact_competence f JOIN gold.dim_competence d ON d.competence_id = f.competence_id
WHERE f.school_pseudo = 'ECOLE_0005'
GROUP BY d.ct ORDER BY AVG(f.score) ASC LIMIT 1
