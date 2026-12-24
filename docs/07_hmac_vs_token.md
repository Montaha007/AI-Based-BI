# Scenario B — HMAC versus random tokens

| Criterion | HMAC-SHA256 + secret scope | Random tokens + mapping table |
|---|---|---|
| What must be protected | The key (one secret) | The whole mapping table |
| Stable across campaigns | Yes, automatically (same key) | Only if the table is kept and reused |
| New school next year | Gets its pseudonym with no lookup | Needs a new row in the table |
| Guessing attack with a public list of schools | Impossible without the key | Impossible (tokens are random) |
| If the secret leaks | All pseudonyms can be reversed by hashing the public list | All pseudonyms are reversed directly |
| Re-identification by authorised people | Recompute from the list, or keep a lookup | Direct lookup |
| Unlinking two campaigns | Rotate the key | Generate a new table |
| Our choice | **Default**: simpler, stable, one secret in a Databricks secret scope | Kept as the fallback if secret scopes are not available in Free Edition |

Both are implemented in `src/aibi/pseudonymiser/pseudonymise.py` (`--method hmac|token`).
**What this project used, to our knowledge.** `RUN_ME.md` describes a run on a PC with the key in a file of the protected zone
(`data/protected/hmac_key.txt`, ignored by Git, never copied to Databricks). The secret scope is what the notebook
`notebooks/01_pseudonymise_databricks.py` uses. A file is weaker than a vault: anyone who can read the folder can read the key.

Neither is anonymisation: quasi-identifiers remain, hence k ≥ 5 and region-level generalisation.
