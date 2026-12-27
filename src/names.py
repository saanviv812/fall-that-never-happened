"""Everyday company names, such as IBM, for the live agent and the web service.
The locked AI test used full names and store.find_company, so that file stays as it was."""
import json
import re

from census import ROOT
from store import find_company

KNOWN: dict[str, int] = json.loads((ROOT / "src/names.json").read_text())
# words that do not make it another company: "Pfizer" is "PFIZER INC", but "IBM" is not "IBM CREDIT LLC"
PLAIN = set("THE INC CORP CORPORATION CO COMPANY COMPANIES LTD LIMITED PLC LP LLC NV SA AG SE GROUP HOLDING HOLDINGS INCORPORATED INTERNATIONAL COM NEW DE".split())


def key(name: str) -> str:
    """"J&J" -> "j&j", "Coca-Cola" -> "coca cola", "Lowe's" -> "lowes" """
    return re.sub(r"[^a-z0-9&]+", " ", re.sub("['’]", "", name.lower())).strip()


def find(db, name: str) -> list[dict]:
    """One company, or several to choose from. A loose match is never accepted silently."""
    number = KNOWN.get(key(name))
    if number:
        rows = db.execute("SELECT id, name FROM company WHERE id = %s", (f"CIK{number:010d}",)).fetchall()
        return [{"id": i, "name": n} for i, n in rows]
    return settle(name, find_company(db, name))


def settle(name: str, found: list[dict]) -> list[dict]:
    typed = set(re.sub(r"[^A-Z0-9 ]+", " ", name.upper()).split())
    same = [c for c in found if not set(c["name"].upper().split()) - typed - PLAIN]
    if len(same) == 1:
        return same
    return found if len(found) != 1 else [*found, {"id": "", "name": "or another company: please give the full name"}]
