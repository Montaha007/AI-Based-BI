"""Name normalisation. Runs in the PROTECTED ZONE only (it sees real names). Plain code, no model."""
from __future__ import annotations

import re

from unidecode import unidecode

# Generic words removed only for the MATCH KEY, never from the canonical name.
GENERIC_WORDS = {
    "ecole", "college", "lycee", "institut", "prive", "privee", "primaire", "preparatoire",
    "pilote", "de", "du", "des", "la", "le", "les", "el", "al", "l", "d",
}


def canonical(name) -> str | None:
    """Lower case, no accents, no punctuation, single spaces."""
    if name is None:
        return None
    s = unidecode(str(name)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s or None


def match_key(name) -> str | None:
    """Canonical name without generic words, used only to compare spellings."""
    c = canonical(name)
    if c is None:
        return None
    words = [w for w in c.split() if w not in GENERIC_WORDS]
    return " ".join(words) or c
