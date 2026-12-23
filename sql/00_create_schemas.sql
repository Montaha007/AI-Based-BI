-- Run once in Databricks Free Edition (SQL editor). Catalog "workspace" is the Free Edition default.
CREATE SCHEMA IF NOT EXISTS workspace.protected COMMENT 'Real names, mapping, raw files. Humans with rights only. No agent.';
CREATE SCHEMA IF NOT EXISTS workspace.bronze    COMMENT 'Pseudonymised raw loads (ingestion agent)';
CREATE SCHEMA IF NOT EXISTS workspace.silver    COMMENT 'Clean data + est_impute, methode_imputation (quality, imputation agents)';
CREATE SCHEMA IF NOT EXISTS workspace.gold      COMMENT 'Star schema for Power BI and the analyst agent';
CREATE SCHEMA IF NOT EXISTS workspace.ops       COMMENT 'Agent log and run state (orchestrator)';

CREATE VOLUME IF NOT EXISTS workspace.protected.raw_files;      -- upload the REAL source files here
CREATE VOLUME IF NOT EXISTS workspace.bronze.landing;           -- pseudonymised files for the agents

CREATE TABLE IF NOT EXISTS workspace.ops.agent_log (
  run_id STRING, ts TIMESTAMP, step STRING, agent STRING, prompt_version STRING, model STRING,
  input_summary STRING, output_summary STRING, output_sha256 STRING, status STRING, error STRING
) COMMENT 'ET3 traceability: one row per agent step. Never contains a real name.';

-- Least privilege (ET2), if your workspace lets you create a second principal (e.g. a service principal
-- or your teammate's account). Free Edition may not allow it: then the code guards in aibi/guards.py
-- are your enforcement, and you say so in the report.
-- GRANT USE SCHEMA, SELECT ON SCHEMA workspace.gold TO `analyst-agent`;
-- REVOKE ALL PRIVILEGES ON SCHEMA workspace.protected FROM `analyst-agent`;
