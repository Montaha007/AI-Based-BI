"""Creates a random HMAC key file for LOCAL use only (fallback if secret scopes are unavailable).
On Databricks prefer:  databricks secrets put-secret bi_secrets hmac_key
"""
import secrets
from pathlib import Path

p = Path(__file__).resolve().parents[1] / "data" / "protected" / "hmac_key.txt"
p.parent.mkdir(parents=True, exist_ok=True)
if p.exists():
    raise SystemExit(f"{p} already exists; delete it only if you accept new pseudonyms")
p.write_text(secrets.token_hex(32))
print(f"Key written to {p}. Never commit it, never show it to an agent or any AI tool.")
