SELECT etat_connectivite, COUNT(DISTINCT school_pseudo) AS nb_etablissements
FROM gold.fact_connectivite WHERE annee = 2017
GROUP BY etat_connectivite ORDER BY etat_connectivite
