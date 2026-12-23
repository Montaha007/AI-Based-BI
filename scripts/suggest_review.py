"""PROTECTED ZONE helper: suggests yes/no for the pairs of review_pairs.csv with fixed rules. No AI model, and no
name is ever printed: only line numbers. A person checks the answers, then re-runs pseudonymise_sources.py.

  python scripts/suggest_review.py --file data/protected/review_pairs.csv

yes   : same kind of school and (almost) the same name once abbreviations, encoding damage and the town are removed
no    : different kind of school (primaire / preparatoire or college / lycee / pilote), or clearly another name
blank : the rules cannot decide, a person must
Answers already written in the file are never changed. A copy is kept next to it (.bak).
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz

STOP = {"de", "du", "des", "la", "le", "les", "el", "al", "l", "d", "av", "avenue", "prive", "privee"}


def parse(name: str, region: str) -> dict:
    s = re.sub(r"a c\b ?", "e", str(name).lower())          # a damaged "é" becomes "a c" after cleaning
    s = re.sub(r"^e p\b|^ep\b", "ecole preparatoire", s.strip())
    words, kind, rest = s.split(), None, []
    for w in words:
        if fuzz.ratio(w, "preparatoire") >= 80 or w == "college":    # in Tunisia a college is a preparatory school
            kind = "preparatoire"
        elif w == "primaire":
            kind = "primaire"
        elif w.startswith("lyc"):
            kind = "lycee"
        elif w not in {"ecole", "pilote"}:
            rest.append(w)
    town = set(region.split())
    core = [w for w in rest if w not in STOP and w not in town]
    return {"kind": kind, "pilote": "pilote" in words, "private": bool({"prive", "privee"} & set(words)),
            "core": core, "digits": re.findall(r"\d+", s)}


def decide(a: str, b: str, region: str) -> tuple[str, str]:
    x, y = parse(a, region), parse(b, region)
    if x["kind"] and y["kind"] and x["kind"] != y["kind"]:
        return "no", "different kind of school"
    if x["pilote"] != y["pilote"]:
        return "no", "only one is a pilote school"
    if not x["core"] or not y["core"]:
        return "", "one name holds only the town"
    if x["digits"] != y["digits"]:
        return "", "a number is in one name only"
    p, q = "".join(x["core"]), "".join(y["core"])
    # a leading el/al may be glued to the word in one spelling only
    r = max(fuzz.ratio(p, q), fuzz.ratio(re.sub(r"^(el|al)", "", p), re.sub(r"^(el|al)", "", q)))
    if r >= 85:
        if bool(x["kind"]) != bool(y["kind"]):
            return "", "same name, but the kind of school is missing in one"
        return ("", "same name, but only one is private") if x["private"] != y["private"] else ("yes", "same name")
    return ("no", "different names") if r < 55 else ("", "names partly alike")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    path = Path(ap.parse_args().file)
    df = pd.read_csv(path, dtype=str).fillna("")
    shutil.copyfile(path, path.with_suffix(".csv.bak"))
    col = "same_school(yes/no)"
    for i, r in df.iterrows():
        if r[col].strip():
            print(f"line {i + 2}: already answered")
            continue
        answer, why = decide(r["name_a"], r["name_b"], r["block"])
        df.at[i, col] = answer
        print(f"line {i + 2}: {answer or 'YOU DECIDE'} ({why})")
    df.to_csv(path, index=False)
    print(df[col].replace("", "you decide").value_counts().to_string())
