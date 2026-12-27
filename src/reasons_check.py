"""Keep one quoted reason for each of the 20 reports, only if it is word for word in the report.
A second AI model compared each quote with the figures in the report.
Run after reasons.py: .venv/Scripts/python src/reasons_check.py
Out: results/reasons.json"""
import json
import re

from census import ROOT
from reasons import FOLDER, text_of
from site_data import NAMES

LEFT, BACK, JOINED, RULE = "a business was sold, separated or closed", "a business was added back", "a related company was merged in", "a new accounting rule"
QUOTES = {  # company number: kind of reason, quote
    1618921: (LEFT, "In fiscal 2021, the Company completed the Alliance Healthcare Sale, pursuant to which the Disposal Group is reported as discontinued operations for all periods presented."),
    200406: (LEFT, "The historical results of the Consumer Health business (which previously represented the Consumer Health business segment) are reflected as discontinued operations in the Company’s Consolidated Financial Statements through the date of the exchange offer"),
    80424: (LEFT, "the results of our Pet Care business are presented as discontinued operations and, as such, have been excluded from continuing operations and from segment results for all periods presented."),
    101829: (LEFT, "The historical results of Carrier and Otis are presented as discontinued operations and, as such, have been excluded from both continuing operations and segment results for all periods presented."),
    51143: (LEFT, "Accordingly, the historical results of Kyndryl are presented as discontinued operations and, as such, have been excluded from continuing operations and segment results for all periods presented."),
    40545: (LEFT, "In connection with the GE Vernova separation, the historical results of GE Vernova and certain assets and liabilities included in the separation are reported in GE Aerospace consolidated financial statements as discontinued operations."),
    5272: (BACK, "ILFC operating results, which were previously presented as discontinued operations, have been reclassified as continuing operations in all periods."),
    1099219: (LEFT, "The results of Brighthouse are reflected in the Company’s consolidated financial statements as discontinued operations"),
    78003: (LEFT, "Beginning in the fourth quarter of 2020, the financial results of the Upjohn Business and the Mylan-Japan collaboration are reflected as discontinued operations for all periods presented."),
    40554: (JOINED, "GECC’s continuing operations now include the run-off insurance operations previously held and managed in our former parent, GECS, and which are reported in corporate items and eliminations."),
    773840: (LEFT, "Results of operations, financial position, and cash flows for the Advanced Materials business are reported as discontinued operations for all periods presented"),
    4447: (LEFT, "As a result of the Corporation’s divestiture of its energy marketing business and terminals network and its cessation of refining at the Port Reading facility, the results of operations for these businesses have been reported as discontinued operations in the Statement of Consolidated Income for all periods presented."),
    30554: (LEFT, "the results of Performance Coatings are presented as discontinued operations and, as such, have been excluded from continuing operations and segment results for all periods presented."),
    1109357: (LEFT, "The separation of Constellation Energy Corporation, including Generation and its subsidiaries, meets the criteria for discontinued operations and as such, Generation's results of operations are presented as discontinued operations and have been excluded from Exelon's continuing operations for all periods presented."),
    1308161: (LEFT, "News Corp has been classified as discontinued operations for all periods presented."),
    40533: (RULE, "We adopted ASC Topic 606 on January 1, 2017, using the retrospective method."),
    935703: (LEFT, "Accordingly, the results of operations of the Family Dollar business are reported as discontinued operations in the accompanying Consolidated Statements of Operations for all periods presented"),
    1019849: (JOINED, "Accordingly, our consolidated financial statements and related notes have been retrospectively recast for all historical comparative periods presented to include the operations of PMG as if the entities had been combined since the beginning of the earliest period presented."),
    1105705: (LEFT, "This recast reflects the financial position and results of operations of the Company’s former Time Inc. segment as discontinued operations for all periods presented."),
}

PARTLY = {5272}  # the report gives a second, smaller cause without its amount


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).replace("'", "’")


def main() -> None:
    out = []
    for case in json.loads((ROOT / "data/reason_candidates.json").read_text()):
        kind, quote = QUOTES.get(case["id"], (None, None))
        page = None
        if quote:
            page = next((n for n in case["pages"] if flat(quote) in flat(text_of((FOLDER / f"{case['sameFrom']}_{n}").read_text(encoding="utf-8")))), None)
            if page is None:
                raise SystemExit(f"Not word for word in the report: {case['name']} {case['id']}")
        base = f"https://www.sec.gov/Archives/edgar/data/{case['id']}/{case['sameFrom'].replace('-', '')}/"
        out.append({"id": case["id"], "name": NAMES.get(case["id"], case["name"]), "years": case["years"], "older": case["mixed"][0], "newer": case["same"][0],
                    "kind": kind, "partly": case["id"] in PARTLY, "quote": quote, "url": base + page if page else None})
        print(case["id"], case["name"], "|", kind, "|", page)
    (ROOT / "results/reasons.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
