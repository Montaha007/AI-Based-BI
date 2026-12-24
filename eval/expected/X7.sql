SELECT annee, COUNT(DISTINCT school_pseudo) AS nb_etablissements
FROM gold.fact_connectivite WHERE etat_connectivite = 'bonne' GROUP BY annee ORDER BY annee
