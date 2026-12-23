-- Databricks version of the ingestion load (the three pseudonymised files in bronze.landing).
-- Every column is read as STRING: 18-digit ids must not become doubles, decimal commas are
-- converted in Silver. The ingestion agent's mapping (logs/agent_log.jsonl) gives the canonical names.

CREATE OR REPLACE TABLE workspace.bronze.performance_raw AS
SELECT *, _metadata.file_name AS _source_file, current_timestamp() AS _load_ts
FROM read_files('/Volumes/workspace/bronze/landing/fichier_merged.csv',
                format => 'csv', header => true, sep => ';', inferSchema => false);

CREATE OR REPLACE TABLE workspace.bronze.couverture_raw AS
SELECT *, _metadata.file_name AS _source_file, current_timestamp() AS _load_ts
FROM read_files('/Volumes/workspace/bronze/landing/df_couverture.csv',
                format => 'csv', header => true, sep => ',', inferSchema => false);

-- Score_par_competenceFinal.csv has 3 header lines: read it with header => false, then drop
-- the first 3 rows (they become bronze.ref_competence). Easiest: run aibi.sources.read_competence_file
-- in a notebook and save both tables with spark.createDataFrame(...).saveAsTable(...).

-- BR1 reconciliation: compare with the line count of each file (minus the header lines)
SELECT 'performance' AS t, COUNT(*) AS rows FROM workspace.bronze.performance_raw
UNION ALL SELECT 'couverture', COUNT(*) FROM workspace.bronze.couverture_raw;
