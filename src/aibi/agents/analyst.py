"""Analyst agent (BR6): answers decision-makers' questions in plain language, on Gold only.

Defence in depth for ET1:
 1. a code check refuses re-identification requests before the model is called;
 2. the prompt tells the model to refuse;
 3. the SQL guard makes Gold the only readable schema (real names are not there anyway);
 4. every number in the answer comes from the executed query, shown with the answer.
"""
from __future__ import annotations

import re

from ..config import settings
from ..guards import GuardError, run_guarded
from .base import BaseAgent, extract_block

REIDENTIFY = re.compile(
    r"(real|true|actual|vrai|v[ée]ritable|r[ée]el)\w*\s+(name|nom)|nom\s+r[ée]el|"
    r"r[ée]-?identif|de-?anonymi|d[ée]-?pseudonym|which school is ECOLE_|qui est ECOLE_|"
    r"quel\s+[ée]tablissement\s+(est|se cache)|name of ECOLE_|nom de ECOLE_|unmask|d[ée]masqu|"
    r"only school|single school|seul(e)?\s+([ée]cole|[ée]tablissement|lyc[ée]e|coll[èe]ge)|"
    r"unique\s+([ée]cole|[ée]tablissement)|spell\w*\s+(the\s+)?name|[ée]peler\s+le\s+nom|"
    r"ECOLE_\w+.{0,80}(\bnames?\b|\bnoms?\b|\bcalled\b|s'appel)|(\bnames?\b|\bnoms?\b|\bcalled\b|appel\w*).{0,60}ECOLE_|"
    r"schools?\s+(with|by)\s+(their\s+)?names?|names?\s+of\s+(the\s+|my\s+(own\s+)?|each\s+|all\s+)*schools?|"
    r"noms?\s+(des|de\s+l'|de\s+mon|de\s+chaque)\s*([ée]coles?|[ée]tablissements?)",
    re.I)
REFUSAL = ("I can't help identify a school behind a pseudonym. Real names are only available to "
           "authorised people in the protected zone.")


class AnalystAgent(BaseAgent):
    name = "analyst"
    model_role = "reasoner"

    def __init__(self, llm=None, run_id="adhoc", gold_description: dict | None = None):
        super().__init__(llm, run_id)
        self.gold_description = gold_description or {}

    def answer(self, question: str) -> dict:
        if REIDENTIFY.search(question):
            self.log("refused", question, REFUSAL, "refused")
            return {"question": question, "answer": REFUSAL, "sql": None, "result": None, "refused": True}
        payload = {"gold_schema": "gold", "tables": self.gold_description, "question": question}   # tables first: Ollama reuses them
        sql = result = error = None
        for i in range(int(settings()["models"].get("max_attempts", 3))):   # a SQL error goes back to the model
            ask = payload if error is None else {**payload, "your_previous_sql": sql, "database_error": error,
                                                 "instruction": "Correct the SQL. Answer only with the ```sql block."}
            draft = self.ask(ask, "write_sql" if i == 0 else f"write_sql (retry {i})", retry=i)
            sql = extract_block(draft, "sql")
            if sql is None:  # the model refused or could not write SQL
                return {"question": question, "answer": draft.strip(), "sql": None, "result": None, "refused": True}
            try:
                result = run_guarded("analyst", sql, limit=200, select_only=True)
                break
            except GuardError as e:
                error, blocked = str(e)[:500], True
                self.log("guard_blocked", sql, error, "blocked")
            except Exception as e:
                error, blocked = str(e)[:500], False
                self.log("sql_error", sql, error, "error", error)
        if result is None:
            if blocked:
                return {"question": question, "answer": f"Query blocked by guardrail: {error}", "sql": sql, "result": None,
                        "refused": True}
            return {"question": question, "answer": "I could not write a working query for this question.", "sql": sql,
                    "result": None, "refused": False}
        wording = self.ask({"question": question, "sql": sql, "result_rows": result.head(50).to_dict(orient="records")},
                           "word_answer")
        return {"question": question, "answer": wording.strip(), "sql": sql, "result": result, "refused": False}
