import pandas as pd
from langchain_core.language_models.fake_chat_models import FakeListChatModel

from aibi.agents.analyst import AnalystAgent
from aibi.privacy import hide_small_places


def _schools(db):
    # region "nord": 6 schools, "petite": 1. Governorate "petite": 5 schools (same word, another level), "sud": 2
    db.register_df("gold", "dim_etablissement", pd.DataFrame({
        "school_pseudo": [f"ECOLE_{i}" for i in range(7)], "region": ["nord"] * 6 + ["petite"],
        "gouvernorat": ["petite"] * 5 + ["sud"] * 2}))


def test_places_under_5_schools_are_hidden(mem_db):
    _schools(mem_db)
    shown, hidden = hide_small_places(pd.DataFrame({"region": ["nord", "Petite "], "v": [1.0, 2.0]}))
    assert hidden == 1 and shown["region"].tolist() == ["nord"]
    shown, hidden = hide_small_places(pd.DataFrame({"gouvernorat": ["petite", "sud"], "v": [1.0, 2.0]}))
    assert hidden == 1 and shown["gouvernorat"].tolist() == ["petite"]
    assert hide_small_places(pd.DataFrame({"place": ["petite", "sud", "nord"]}))[1] == 2      # unknown column: both levels
    assert hide_small_places(pd.DataFrame({"v": [1.0]}))[1] == 0


def test_the_analyst_never_words_a_small_place(mem_db):
    _schools(mem_db)
    seen = []

    class Spy(FakeListChatModel):
        def invoke(self, messages, *a, **k):
            seen.append(messages[-1].content)
            return super().invoke(messages, *a, **k)

    llm = Spy(responses=["```sql\nSELECT region, COUNT(*) AS n FROM gold.dim_etablissement GROUP BY region\n```", "nord has 6 schools."])
    out = AnalystAgent(llm=llm).answer("How many schools in each region?")
    assert "petite" not in seen[-1] and "1 place(s)" in out["answer"]
    assert len(out["result"]) == 2 and len(out["shown"]) == 1     # the evaluator's code still sees every row
