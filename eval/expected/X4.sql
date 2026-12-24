SELECT COUNT(DISTINCT id_candidat) AS nb_candidats, COUNT(DISTINCT id_equipe) AS nb_equipes
FROM gold.fact_participation WHERE school_pseudo = 'ECOLE_0005'
