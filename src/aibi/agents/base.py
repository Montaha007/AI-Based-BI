"""Shared agent plumbing: versioned prompts, model call, parsing, logging.

Rule for every agent (brief, section 2): the model PROPOSES (SQL, a JSON plan, an explanation);
deterministic code CHECKS and RUNS it. A number shown to anyone comes from executed code.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage

from ..config import ROOT, settings
from ..llm import get_llm
from ..logging_utils import log_step

PROMPTS = ROOT / "prompts"


def latest_prompt(agent: str) -> tuple[str, str]:
    """Return (version, text) of the highest prompts/<agent>_vN.md."""
    files = sorted(PROMPTS.glob(f"{agent}_v*.md"), key=lambda p: int(re.search(r"_v(\d+)", p.stem).group(1)))
    if not files:
        raise FileNotFoundError(f"No prompt for {agent} in {PROMPTS}")
    f = files[-1]
    return f.stem.split("_")[-1], f.read_text(encoding="utf-8")


def extract_block(text: str, lang: str) -> str | None:
    m = re.search(rf"```{lang}\s*(.*?)```", text, flags=re.S | re.I)
    return m.group(1).strip() if m else None


def extract_json(text: str):
    block = extract_block(text, "json")
    if block is None:
        m = re.search(r"(\{.*\}|\[.*\])", text, flags=re.S)
        block = m.group(1) if m else None
    if block is None:
        raise ValueError("The model returned no JSON")
    return json.loads(block)


class BaseAgent:
    name: str = "base"
    model_role: str = "reasoner"

    def __init__(self, llm=None, run_id: str = "adhoc"):
        self.llm = llm or get_llm(self.model_role)
        self.run_id = run_id
        self.prompt_version, self.system_prompt = latest_prompt(self.name)

    @property
    def model_name(self) -> str:
        return getattr(self.llm, "model", None) or settings()["models"].get(self.model_role, "?")

    def ask(self, payload, step: str, retry: int = 0) -> str:
        user = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False, default=str, indent=1)
        llm = self.llm
        if retry and hasattr(llm, "num_ctx"):    # at temperature 0 a model repeats the same wrong answer word for word
            llm = llm.model_copy(update={"temperature": 0.2 * retry, "seed": 42 + retry})
        messages = [SystemMessage(content=self.system_prompt), HumanMessage(content=user)]
        try:
            for wait in (15, 45, None):     # Ollama can run out of memory for a moment: wait, then try again
                try:
                    reply = llm.invoke(messages).content
                    break
                except Exception as e:
                    if wait is None or not re.search(r"out-of-memory|terminated|failed to allocate", str(e)):
                        raise
                    self.log(f"{step}: model stopped", "", f"new try in {wait} s", "error", str(e)[:300])
                    time.sleep(wait)
        except Exception as e:  # logged, then re-raised so the orchestrator can stop and resume
            log_step(self.run_id, step, self.name, self.prompt_version, self.model_name, user, "", "error", str(e))
            raise
        log_step(self.run_id, step, self.name, self.prompt_version, self.model_name, user, reply, "ok")
        return reply

    def ask_checked(self, payload: dict, step: str, check, fallback=None) -> tuple:
        """Ask, let CODE check the reply, and send the error back to the model if it is wrong.

        check(reply) returns the parsed value or raises. After models.max_attempts tries, fallback() (written by
        a person) is used and logged with status "fallback". Returns (value, "model" | "fallback", attempts)."""
        error, attempts = None, int(settings()["models"].get("max_attempts", 3))
        for i in range(1, attempts + 1):
            ask = payload if error is None else {**payload, "your_previous_answer_was_wrong": error,
                                                 "instruction": "Correct this error and answer again in the same format."}
            reply = self.ask(ask, step if i == 1 else f"{step} (retry {i - 1})", retry=i - 1)
            try:
                value = check(reply)
                self.log(f"{step}: check", f"attempt {i}", "accepted")
                return value, "model", i
            except Exception as e:   # bad JSON, guard, SQL error or a result that differs from the contract
                error = f"{type(e).__name__}: {e}"[:600]
                self.log(f"{step}: check", f"attempt {i}", "rejected", "rejected", error)
        if fallback is None:
            raise RuntimeError(f"{self.name}: no valid answer for '{step}' after {attempts} attempts. Last error: {error}")
        self.log(f"{step}: check", error, "human-written reference used", "fallback")
        return fallback(), "fallback", attempts

    def log(self, step: str, inp, out, status="ok", error=None):
        log_step(self.run_id, step, self.name, self.prompt_version, self.model_name, inp, out, status, error)
