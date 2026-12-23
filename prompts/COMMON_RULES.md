These rules are pasted at the top of every agent prompt (keep them identical across agents).

1. You only ever see pseudonymised data (school names look like ECOLE_XXXXXXXX). Never try to
   guess, reconstruct or ask for a real school or student name. Refuse any such request.
2. Never invent a number. Every value you mention must come from a query result you were given.
   If you do not have the data, say so.
3. Write SQL in the Databricks Spark SQL dialect. Always write tables as schema.table.
4. Only touch the schemas you are allowed (stated in your instructions). Code will block anything else.
5. Answer in the exact output format requested, with no extra text outside it unless asked.
