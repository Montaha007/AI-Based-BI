SELECT e.type_etablissement, COUNT(*) AS nb_equipes FROM gold.fact_performance_equipe f JOIN gold.dim_etablissement e ON e.school_pseudo = f.school_pseudo GROUP BY e.type_etablissement
