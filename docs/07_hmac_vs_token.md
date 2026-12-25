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
| Our choice | **Used**: simpler, stable, one secret to protect | Kept as the fallback |

Both are implemented in `src/aibi/pseudonymiser/pseudonymise.py` (`--method hmac|token`).
**Where the key was.** The run of 23 December 2026 used a key file in the protected zone of the PC
(`data/protected/hmac_key.txt`, ignored by Git), not the Databricks secret. The secret scope is what the notebook
`notebooks/01_pseudonymise_databricks.py` would use. A file is weaker than a vault: anyone who can read the folder can read the key.

Neither is anonymisation: quasi-identifiers remain, hence k ≥ 5 and region-level generalisation.
