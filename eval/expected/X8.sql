SELECT ROUND(AVG(CASE WHEN est_impute THEN 1.0 ELSE 0 END), 4) AS part_imputee FROM gold.fact_connectivite
