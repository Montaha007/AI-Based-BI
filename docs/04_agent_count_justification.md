# Activity 1.4 — Why seven agents (plus an orchestrator)

We use seven agents under one orchestrator, plus a pseudonymiser that is plain code. We applied
the brief's split/merge criteria to each boundary.

**Why not one fewer.** Each pair we considered merging fails at least one criterion. Quality and
imputation have different tools (SQL rules versus scikit-learn experiments), different failure
modes (a bad rule versus a biased estimate), and a human checkpoint between them (mass
imputation). Gold modeling and KPI/DAX could share context, but Gold writes need approval
and KPIs are read-only, so they need different permissions. The analyst and the evaluator must
be separate so that no agent grades itself (ET6). Ingestion is the only agent that touches files;
merging it with quality would give a file-reading agent write access to Silver.

**Why not one more.** We did not create a separate "connectivity rule" agent or "anomaly report"
agent: the rule is deterministic code (BR3 must not depend on a model) and the report is a count
done by code. We did not make the pseudonymiser an agent: it sees real names, and the brief forbids
sending those to any model. A DAX checking *agent* (a second model reading the formulas) would add
exchanges without more reliability. What was missing is a DAX **tester**, and it is code: `scripts/dax_tester.py` runs the
measures in Power BI under filters and compares them with the SQL. It finds errors that a check of the total cannot see.

**The orchestrator is not an agent like the others.** It has no model-written output that touches
data, reads no business tables and holds only state and approvals. Its permissions are the
narrowest: the `ops` schema.
