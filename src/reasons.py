"""Find the sentence in a filing that explains why last year's number changed.
Run: .venv/Scripts/python src/reasons.py
Needs SEC_CONTACT, see .env.example
In: site/public/companies.json  Out: data/filings/ (the reports), data/reason_candidates.json"""
import html
import json
import re
import time

import httpx

from census import ROOT
from store import setting

FOLDER = ROOT / "data/filings"
CAUSE = re.compile(r"discontinued operation|recast|reclassif|restat|retrospective|prior[- ](year|period)s? (amounts|results|information|financial|have|has|were)|Topic 606|ASU 2014-09", re.I)
CHANGE = re.compile(r"all periods|prior period|prior year|previously reported|periods presented|comparative|historical|excluded from|retrospective", re.I)


def cases() -> list[dict]:
    """The rule is in DECISIONS.md: largest companies whose revenue direction reverses, one year each."""
    out = []
    for c in json.loads((ROOT / "site/public/companies.json").read_text()):
        # only pairs where last year's older number was reported before the report that shows both years
        rows = [r for r in c["reversed"] if r["measure"] == "revenue" and r["years"][1] >= "2012" and r["mixedFrom"][1] == r["sameFrom"]
                and r["mixedFiled"][0] < r["sameFiled"]]
        if rows:
            out.append({"id": c["id"], "name": c["name"], **rows[0]})
    out.sort(key=lambda r: -r["mixed"][0])
    return out[:20] + [r for r in out[20:] if r["id"] == 51143]


def fetch(web: httpx.Client, url: str) -> httpx.Response:
    time.sleep(0.4)  # the SEC allows ten requests a second
    answer = web.get(url)
    answer.raise_for_status()
    return answer


def text_of(page: str) -> str:
    page = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", page)
    page = re.sub(r"(?i)</(p|div|tr|td|h\d|li)>|<br\s*/?>", "\n", page)
    return html.unescape(re.sub(r"<[^>]+>", "", page)).replace("\xa0", " ")


def sentences(text: str) -> list[str]:
    found = []
    for block in text.split("\n"):
        for s in re.split(r"(?<=[.;])\s+(?=[A-Z])", re.sub(r"\s+", " ", block).strip()):
            if 60 < len(s) < 900 and CAUSE.search(s) and CHANGE.search(s) and s not in found:
                found.append(s)
    return found


def main() -> None:
    contact = setting("SEC_CONTACT")
    FOLDER.mkdir(parents=True, exist_ok=True)
    out = []
    with httpx.Client(headers={"User-Agent": f"student research project {contact}"}, timeout=40, follow_redirects=True) as web:
        for case in cases():
            base = f"https://www.sec.gov/Archives/edgar/data/{case['id']}/{case['sameFrom'].replace('-', '')}/"
            listing = FOLDER / f"{case['sameFrom']}.json"
            if not listing.exists():
                listing.write_text(fetch(web, base + "index.json").text, encoding="utf-8")
            files = json.loads(listing.read_text(encoding="utf-8"))["directory"]["item"]
            # the main report and exhibit 13 are the large pages. R1.htm and similar are single tables
            pages = [f["name"] for f in files if re.search(r"\.html?$", f["name"]) and not re.match(r"R\d+\.htm|.*index", f["name"]) and int(f["size"] or 0) > 400_000]
            found = []
            for name in pages:
                saved = FOLDER / f"{case['sameFrom']}_{name}"
                if not saved.exists():
                    saved.write_text(fetch(web, base + name).text, encoding="utf-8")
                found += [{"text": s, "url": base + name} for s in sentences(text_of(saved.read_text(encoding="utf-8")))]
            out.append({**case, "pages": pages, "sentences": found})
            print(case["name"], case["years"][1], len(pages), "pages,", len(found), "sentences", flush=True)
    (ROOT / "data/reason_candidates.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
