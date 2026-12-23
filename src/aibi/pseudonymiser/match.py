"""Group different spellings of the same school across BOTH source files (Scenario A x B conflict).

TF-IDF on character n-grams + cosine similarity, then union-find over close pairs.
Runs in the PROTECTED ZONE, BEFORE pseudonymisation, so one school gets one pseudonym
even when the two files spell it differently. Agents never see this step's input.

Output decisions:
  auto   : similarity >= auto_threshold, merged automatically
  review : review_threshold <= similarity < auto_threshold, a PERSON must confirm (CSV)
"""
from __future__ import annotations

import re
from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from .normalise import canonical, match_key
from .pseudonymise import school_type


def may_be_two_schools(a: str, b: str) -> bool:
    """A lycee and a college often share a name and a town. The match key ignores these words, so the kind of
    school, "pilote" and numbers are compared here: if they differ, a person decides, never the similarity."""
    ka, kb = school_type(a), school_type(b)
    known = {"lycee", "college", "ecole preparatoire", "ecole primaire", "institut"}
    return ((ka in known and kb in known and ka != kb) or ("pilote" in a.split()) != ("pilote" in b.split())
            or re.findall(r"\d+", a) != re.findall(r"\d+", b))


class _UnionFind:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def cluster_names(names: list[str], blocks: list[str] | None = None, *,
                  auto_threshold: float = 0.85, review_threshold: float = 0.60,
                  n_neighbors: int = 5, confirmed_pairs: set[tuple[str, str]] | None = None):
    """Return (mapping DataFrame, review DataFrame).

    names  : every raw school name from both files (duplicates allowed)
    blocks : optional same-length list (e.g. governorate); names in different blocks never merge
    confirmed_pairs : (canonical_a, canonical_b) pairs a person approved in the review CSV
    """
    df = pd.DataFrame({"raw_name": names, "block": blocks if blocks is not None else [""] * len(names)})
    df["canonical"] = df["raw_name"].map(canonical)
    df = df.dropna(subset=["canonical"])
    uniq = df[["canonical", "block"]].drop_duplicates().reset_index(drop=True)
    uniq["key"] = uniq["canonical"].map(match_key)

    uf = _UnionFind(len(uniq))
    review_rows = []
    if len(uniq) > 1:
        vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
        X = vec.fit_transform(uniq["key"])
        k = min(n_neighbors + 1, len(uniq))
        nn = NearestNeighbors(n_neighbors=k, metric="cosine").fit(X)
        dist, idx = nn.kneighbors(X)
        seen = set()
        for i in range(len(uniq)):
            for d, j in zip(dist[i], idx[i]):
                if i == j:
                    continue
                a, b = sorted((i, int(j)))
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                if uniq.at[a, "block"] != uniq.at[b, "block"]:
                    continue
                sim = 1 - float(d)
                pair = tuple(sorted((uniq.at[a, "canonical"], uniq.at[b, "canonical"])))
                sure = sim >= auto_threshold and not may_be_two_schools(*pair)
                if sure or (confirmed_pairs and pair in confirmed_pairs):
                    uf.union(a, b)
                elif sim >= review_threshold:
                    review_rows.append({"name_a": pair[0], "name_b": pair[1], "block": uniq.at[a, "block"],
                                        "similarity": round(sim, 3), "same_school(yes/no)": ""})

    uniq["cluster"] = [uf.find(i) for i in range(len(uniq))]
    # cluster label = most frequent spelling among the raw rows
    counts = Counter(zip(df["canonical"], df["block"]))
    uniq["freq"] = [counts[(c, b)] for c, b in zip(uniq["canonical"], uniq["block"])]
    label = (uniq.sort_values(["cluster", "freq", "canonical"], ascending=[True, False, True])
                 .groupby("cluster")["canonical"].first())
    uniq["cluster_name"] = uniq["cluster"].map(label)
    mapping = df.merge(uniq[["canonical", "block", "cluster_name"]], on=["canonical", "block"], how="left")
    mapping = mapping[["raw_name", "block", "canonical", "cluster_name"]].drop_duplicates()
    review = pd.DataFrame(review_rows, columns=["name_a", "name_b", "block", "similarity", "same_school(yes/no)"])
    return mapping.reset_index(drop=True), review
