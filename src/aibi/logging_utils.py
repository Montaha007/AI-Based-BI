"""Traceability log (ET3): one record per agent step, attributable to an agent and a prompt version.

Written to logs/agent_log.jsonl always, and to <ops>.agent_log on the backend when available.
Never put real names in a log: only pseudonymised data reaches agents in the first place,
and scripts/leak_scan.py checks the logs afterwards.
"""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from pathlib import Path

from .config import OUT

LOG_DIR = OUT / "logs"


def new_run_id() -> str:
    return time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]


def _short(text, n=2000):
    text = text if isinstance(text, str) else json.dumps(text, default=str, ensure_ascii=False)
    return text if len(text) <= n else text[:n] + f"... [{len(text) - n} more chars]"


def log_step(run_id: str, step: str, agent: str, prompt_version: str, model: str,
             input_summary, output_summary, status: str, error: str | None = None) -> dict:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    rec = {
        "run_id": run_id,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "step": step,
        "agent": agent,
        "prompt_version": prompt_version,
        "model": model,
        "input_summary": _short(input_summary),
        "output_summary": _short(output_summary),
        "output_sha256": hashlib.sha256(_short(output_summary, 10**9).encode()).hexdigest()[:16],
        "status": status,
        "error": error,
    }
    with open(LOG_DIR / "agent_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec
