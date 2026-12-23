SELECT gouvernorat,
       ROUND(AVG(CASE WHEN etat_connectivite = 'mauvaise' THEN 1.0 ELSE 0 END), 3) AS part_mauvaise
FROM gold.fact_connectivite WHERE annee = 2017
GROUP BY gouvernorat HAVING COUNT(DISTINCT school_pseudo) >= 5
ORDER BY part_mauvaise DESC LIMIT 1
