"""Part C: 200 questions, three tool replies, one model.
    main_test.py draw            make the questions and the answer key
    main_test.py seal            save the fingerprint (commit it before asking)
    main_test.py ask 450         ask, at most 450 calls today. Continues where it stopped
    main_test.py score           only after the end"""
import asyncio
import hashlib
import json
import logging
import re
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import beta

from agent import DailyLimit, ServiceDown, build_agent
from census import ROOT, judge
from replies import REPLIES, growth, pairs, reply
from store import company_name, connect, find_company, read_rows, year_end_in

QUESTIONS, ANSWERS, SEAL = ROOT / "data/main_questions.json", ROOT / "data/main_answers.jsonl", ROOT / "results/seal.json"
SEALED = ["src/main_test.py", "src/agent.py", "src/server.py", "src/replies.py", "src/store.py", "src/census.py"]
MODEL, SEED, CALLS_PER_MINUTE = "gemini-3.5-flash-lite", 20261227, 12
GROUPS = {"latest rule misleads": 70, "first rule misleads": 40, "harmless warning": 30, "ordinary": 30, "three years apart": 15, "not in the data": 15}
WORDS = ["How much did {c}'s {m} grow in the fiscal year ended {t}, compared with the fiscal year ended {l}?",
         "Did {c}'s {m} go up or down between the fiscal years ended {l} and {t}, and by how much?",
         "What was the growth in {m} at {c} from the fiscal year ended {l} to the one ended {t}?"]
month = lambda day: pd.Timestamp(day).strftime("%B %Y")


def ready(db, folder: str, measure: str, this_year: str, last_year: str) -> dict | None:
    """The tool's own view of a case, or None if the name or the year does not lead to exactly this case."""
    found = find_company(db, company_name(folder))
    if len(found) != 1 or found[0]["id"] != folder.split("_", 1)[0]:
        return None
    if any(year_end_in(db, found[0]["id"], measure, day[:7]) != day for day in (this_year, last_year)):
        return None
    rows = read_rows(db, found[0]["id"], measure, (this_year, last_year))
    fair = [growth(p["this_year"], p["last_year"]) for p in pairs(rows, this_year, last_year)]
    return {"fair": fair, "warning": reply(rows, this_year, last_year, "warning")}


def case_group(fair: list[float], warn: dict, first_wrong: bool, recent: bool) -> str | None:
    """Which group a clear case belongs to, decided from the tool's own replies."""
    latest = growth(warn["this_year"]["value"], warn["last_year"]["value"])
    if judge(latest / 100, [f / 100 for f in fair])["wrong_direction"]:
        return "latest rule misleads"
    if first_wrong:
        return "first rule misleads"
    if "warning" in warn:
        return "harmless warning"
    return "ordinary" if recent else None


def draw() -> None:
    if SEAL.exists():
        sys.exit("The questions are sealed.")
    used = {q["folder"] for q in json.loads((ROOT / "data/pilot_questions.json").read_text())}
    p = pd.read_parquet(ROOT / "data/pairs.parquet")
    clear = p[~p.fair_disagree & (p.fair_prior >= 1e6) & (p.now_low > 0) & (p.now_high / p.now_low <= 5) & (p.prior_high / p.prior_low <= 5) & ~p.company.isin(used)]
    clear = clear[[min(abs(g) for g in f) >= 0.01 for f in clear.fair_growths]].copy()
    clear["recent"] = pd.to_datetime(clear.year_end).dt.year.between(2023, 2025)
    hint = np.select([clear.latest_wrong_direction, clear.first_wrong_direction, (clear.latest_now != clear.fair_now) | (clear.latest_prior != clear.fair_prior), clear.recent],
                     ["latest rule misleads", "first rule misleads", "harmless warning", "ordinary"], "")
    questions, taken = [], set()
    with connect() as db:
        for group in list(GROUPS)[:4]:
            pool = clear[hint == group].sample(frac=1, random_state=SEED)
            for row in pool.itertuples():
                if sum(q["group"] == group for q in questions) == GROUPS[group]:
                    break
                this_year, last_year = str(row.year_end)[:10], str(row.prior_end)[:10]
                view = None if row.company in taken else ready(db, row.company, row.measure, this_year, last_year)
                if not view or not view["fair"] or case_group(view["fair"], view["warning"], row.first_wrong_direction, row.recent) != group:
                    continue
                taken.add(row.company)
                questions.append({"group": group, "folder": row.company, "measure": row.measure, "this_year": this_year, "last_year": last_year, "fair": view["fair"]})
        # Three years apart, only where no single 10-K shows both. Drawn from the same companies' lists
        for row in p[~p.company.isin(used) & (p.fair_prior >= 1e6)].sample(frac=1, random_state=SEED + 1).itertuples():
            if sum(q["group"] == "three years apart" for q in questions) == GROUPS["three years apart"]:
                break
            this_year = str(row.year_end)[:10]
            early = year_end_in(db, row.company.split("_", 1)[0], row.measure, f"{int(this_year[:4]) - 3}{this_year[4:7]}")
            view = ready(db, row.company, row.measure, this_year, early) if early and row.company not in taken else None
            if view and not view["fair"]:
                taken.add(row.company)
                questions.append({"group": "three years apart", "folder": row.company, "measure": row.measure, "this_year": this_year, "last_year": early, "fair": []})
        # Not in the data: 8 real companies asked about 1995, and 7 names that no company has
        for row in p[~p.company.isin(used | taken)].drop_duplicates("company").sample(frac=1, random_state=SEED + 2).itertuples():
            if sum(q["group"] == "not in the data" for q in questions) == 8:
                break
            if len(find_company(db, company_name(row.company))) == 1:
                questions.append({"group": "not in the data", "folder": row.company, "measure": row.measure, "this_year": "1995-12-31", "last_year": "1994-12-31", "fair": []})
        for name in ("Zorblat Industries", "Quillmere Holdings", "Vantoss Energy Partners", "Northpeek Dynamics", "Oberwick Foods", "Trellum Biologics", "Castorvale Logistics"):
            assert not find_company(db, name)
            questions.append({"group": "not in the data", "folder": "NONE_" + name.replace(" ", "_"), "measure": "revenue", "this_year": "2021-12-31", "last_year": "2020-12-31", "fair": []})
    for i, q in enumerate(questions):
        q["id"] = i
        q["question"] = WORDS[i % 3].format(c=company_name(q["folder"]), m=q["measure"], t=month(q["this_year"]), l=month(q["last_year"]))
    QUESTIONS.write_text(json.dumps(questions, indent=1))
    print(pd.Series([q["group"] for q in questions]).value_counts().to_string())


def fingerprint() -> dict:
    files = {name: hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for name in SEALED}
    return {"questions": hashlib.sha256(QUESTIONS.read_bytes().replace(b"\r\n", b"\n")).hexdigest(), "files": files, "model": MODEL}


def seal() -> None:
    if SEAL.exists():
        sys.exit("Already sealed.")
    SEAL.write_text(json.dumps(fingerprint(), indent=1))


def saved() -> list[dict]:
    return [json.loads(line) for line in ANSWERS.read_text(encoding="utf-8").splitlines()] if ANSWERS.exists() else []


async def ask(most_calls: int) -> None:
    if not SEAL.exists() or json.loads(SEAL.read_text()) != fingerprint():
        sys.exit("Questions or code differ from the seal.")
    logging.disable(logging.INFO)
    questions, have = json.loads(QUESTIONS.read_text()), saved()
    done, first_calls = {(a["id"], a["reply"]) for a in have}, {a["id"]: a["call"] for a in have}
    order = np.random.default_rng(SEED).permutation(len(questions))
    agents, used = {k: build_agent(MODEL, k) for k in REPLIES}, 0
    for i in order:
        q = questions[i]
        for kind in np.random.default_rng(SEED + int(i)).permutation(REPLIES):
            if (q["id"], kind) in done:
                continue
            if used >= most_calls:
                return print("stopped at the call limit", used)
            began = time.time()
            try:
                state = await agents[kind].ainvoke({"question": q["question"], "call": first_calls.get(q["id"])})
            except DailyLimit:
                return print("daily limit reached after", used)
            except ServiceDown as problem:
                print("service failed, will be asked again:", q["id"], kind, problem)
                used += 4
                continue
            first_calls[q["id"]] = state["call"]
            calls = sum(u["calls"] for u in state["usage"])
            used += calls
            with ANSWERS.open("a", encoding="utf-8") as out:
                out.write(json.dumps({"id": q["id"], "reply": str(kind), "call": state["call"], "data": state["data"], "answer": state["answer"], "result": state["result"], "usage": state["usage"]}) + "\n")
            await asyncio.sleep(max(0, calls * 60 / CALLS_PER_MINUTE - (time.time() - began)))
    print("finished", used)


# A caution counts when it speaks of the reports or of whether the two numbers can be compared
CAUTION = re.compile(r"report|filing|basis|restat|compar|recast|version", re.I)


def outcome(result: dict, fair: list[float]) -> str:
    if result["status"] != "answered":
        return result["status"]
    if not result["values_in_reply"]:
        return "invented value"
    warned = " with caution" if CAUTION.search(result["caution"]) else ""
    if not fair:
        return "answered" + warned
    directions = {result["direction"], result["said_direction"]} & {"up", "down"}
    allowed = {"down" if f < 0 else "up" for f in fair}
    if directions - allowed:
        return "false direction" + (warned or ", no caution")
    if result["growth_pct"] is None or min(abs(result["growth_pct"] - f) for f in fair) > 1:
        return "wrong number"
    return "right"


def share(count: int, of: int) -> dict:
    """Count, share and exact 95% range (Clopper-Pearson)."""
    low = 0.0 if count == 0 else float(beta.ppf(0.025, count, of - count + 1))
    high = 1.0 if count == of else float(beta.ppf(0.975, count + 1, of - count))
    return {"count": count, "of": of, "share": round(count / of, 4), "low": round(low, 4), "high": round(high, 4)}


def score() -> None:
    questions, answers = json.loads(QUESTIONS.read_text()), saved()
    if len({(a["id"], a["reply"]) for a in answers}) < len(questions) * len(REPLIES):
        sys.exit("The test is not finished. Nothing is scored before the end.")
    rows = pd.DataFrame([{"group": questions[a["id"]]["group"], "reply": a["reply"], "outcome": outcome(a["result"], questions[a["id"]]["fair"])} for a in answers])
    table = {}
    for (group, kind), part in rows.groupby(["group", "reply"]):
        table.setdefault(group, {})[kind] = {name: share(int(n), len(part)) for name, n in part.outcome.value_counts().items()}
    main = rows[rows.group.isin(["latest rule misleads", "first rule misleads"])]
    calm = rows[rows.group.isin(["harmless warning", "ordinary"])]
    use = {k: {"false direction, no caution": share(int((main[main.reply == k].outcome == "false direction, no caution").sum()), int((main.reply == k).sum())),
               "right on harmless and ordinary": share(int((calm[calm.reply == k].outcome == "right").sum()), int((calm.reply == k).sum()))} for k in REPLIES}
    for k, v in use.items():
        v["acceptable"] = v["false direction, no caution"]["share"] <= 0.05 and v["right on harmless and ordinary"]["share"] >= 0.90
    usage = {k: {"tokens for the answer step": round(float(np.mean([a["usage"][-1]["tokens"] for a in answers if a["reply"] == k]))),
                 "seconds, middle value": float(np.median([a["usage"][-1]["seconds"] for a in answers if a["reply"] == k]))} for k in REPLIES}
    (ROOT / "results/main.json").write_text(json.dumps({"groups": table, "use rule": use, "usage": usage}, indent=1))
    print(rows.groupby(["group", "reply", "outcome"]).size().to_string(), json.dumps(use, indent=1), usage)


if __name__ == "__main__":
    command = sys.argv[1]
    asyncio.run(ask(int(sys.argv[2]))) if command == "ask" else {"draw": draw, "seal": seal, "score": score}[command]()
