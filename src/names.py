"""Everyday company names, such as IBM, for the live agent and the web service.
The locked AI test used full names and store.find_company, so that file stays as it was."""
import json
import re
from functools import lru_cache

from census import ROOT
from site_data import NAMES, tidy

# words that do not make it another company: "Pfizer" is "PFIZER INC", but "IBM" is not "IBM CREDIT LLC"
PLAIN = set("THE AND INC CORP CORPORATION CO COMPANY COMPANIES LTD LIMITED PLC LP LLC NV SA AG SE INCORPORATED COM NEW DE".split())


@lru_cache(maxsize=40_000)  # cleaning 13,609 names is most of the work, so each is cleaned once
def words_of(name: str) -> tuple[str, ...]:
    words = re.sub(r"[^A-Z0-9]+", " ", re.sub("['’]", "", name.upper()))
    return tuple(re.sub(r"(?<=[A-Z]{2}) S\b", "S", words).split())


@lru_cache(maxsize=40_000)
def core(name: str) -> str:
    """"Coca-Cola Company" and "COCA COLA CO" -> "COCA COLA", "Macy's" and "Macy s Inc" -> "MACYS" """
    words = words_of(name)
    return " ".join([w for w in words if w not in PLAIN] or words)


KNOWN = {core(name): number if isinstance(number, list) else [number] for name, number in json.loads((ROOT / "src/names.json").read_text()).items()}


def choose(name: str, every: list[tuple[str, str]]) -> list[dict]:
    """One company, or several to choose from. A loose match is never accepted silently.
    every: number and name of each company in the data. An SEC number is also accepted as a name."""
    typed = core(name)
    if not typed:
        return []
    exact = [(i, n) for i, n in every if words_of(n) == words_of(name)]
    if len(exact) == 1:  # "Raytheon Co" is one company, "Raytheon" can be two
        return [{"id": exact[0][0], "name": NAMES.get(int(exact[0][0][3:])) or tidy(exact[0][1])}]
    numbers = [int(typed)] if re.fullmatch(r"\d{4,10}", typed) else KNOWN.get(typed)
    if numbers:
        found = [(i, n) for i, n in every if int(i[3:]) in numbers]
        sure = len(numbers) == 1
    else:
        found = [(i, n) for i, n in every if core(n) == typed]
        longer = [(i, n) for i, n in every if core(n).startswith(typed + " ")]  # "Vertex" can also be Vertex Pharmaceuticals
        sure = len(found) == 1 and not longer
        found = (found + longer)[:6]
    named = [{"id": i, "name": NAMES.get(int(i[3:])) or tidy(n)} for i, n in found]
    if sure or not named:
        return named
    listed = [{**c, "name": f"{c['name']} (SEC number {int(c['id'][3:])})"} for c in named]
    return listed if len(listed) > 1 else [*listed, {"id": "", "name": "or another company, by its full name"}]


KEPT = {}  # all company names, read once. They change only when the database is filled again


def find(db, name: str) -> list[dict]:
    if "names" not in KEPT:  # set in one step, so two requests at the same time cannot fill it twice
        KEPT["names"] = db.execute("SELECT id, name FROM company ORDER BY name").fetchall()
    return choose(name, KEPT["names"])
