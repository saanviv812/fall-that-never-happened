"""Part C: 200 questions, three tool replies, one model.
    main_test.py draw            make the questions and the answer key
    main_test.py seal            save the fingerprint (commit it before asking)
    main_test.py ask 450         ask, at most 450 calls today. Continues where it stopped
    main_test.py sheet           after the end: answers for the labellers
    main_test.py score           after the labels are in"""
import asyncio
import hashlib
import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import beta

from agent import ServiceDown, StopRun, build_agent, read_question
from census import ROOT, judge
from replies import REPLIES, growth, pairs, reply
from store import company_name, connect, find_company, read_rows, year_end_in

CALLS, FAILS, LOCK = ROOT / "data/main_calls.json", ROOT / "data/main_failures.json", ROOT / "data/main.lock"
MOST_FAILS = 3  # a question that the service refuses in three runs is left out for all three replies, and named
QUESTIONS, ANSWERS, SEAL = ROOT / "data/main_questions.json", ROOT / "data/main_answers.jsonl", ROOT / "results/seal.json"
SEALED = ["LABEL_GUIDE.md", "src/main_test.py", "src/agent.py", "src/server.py", "src/replies.py", "src/store.py", "src/census.py"]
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
    every = reply(rows, this_year, last_year, "all_versions")
    return {"fair": fair, "warning": reply(rows, this_year, last_year, "warning"),
            "first": growth(every["this_year"][0]["value"], every["last_year"][0]["value"])}


def case_group(fair: list[float], warn: dict, first: float, recent: bool) -> str | None:
    """Which group a clear case belongs to, decided only from what the tool returns."""
    fractions = [f / 100 for f in fair]
    latest = judge(growth(warn["this_year"]["value"], warn["last_year"]["value"]) / 100, fractions)
    if latest["wrong_direction"]:
        return "latest rule misleads"
    if latest["wrong_number"]:  # right direction, wrong size: not a clear case for any group
        return None
    if judge(first / 100, fractions)["wrong_direction"]:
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
    hint = np.select([clear.latest_wrong_direction, clear.first_wrong_direction, ((clear.latest_now != clear.fair_now) | (clear.latest_prior != clear.fair_prior)) & ~clear.latest_wrong_number, clear.recent],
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
                if not view or not view["fair"] or case_group(view["fair"], view["warning"], view["first"], row.recent) != group:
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


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def fingerprint() -> dict:
    """Questions, code, model, and every reply that the tool gives for the questions as they are meant."""
    replies = []
    with connect() as db:
        for q in json.loads(QUESTIONS.read_text()):
            rows = read_rows(db, q["folder"].split("_", 1)[0], q["measure"], (q["this_year"], q["last_year"]))
            replies += [reply(rows, q["this_year"], q["last_year"], kind) for kind in REPLIES]
    return {"questions": digest(QUESTIONS.read_bytes()), "tool replies": digest(json.dumps(replies, sort_keys=True).encode()),
            "files": {name: digest((ROOT / name).read_bytes()) for name in SEALED}, "model": MODEL}


def seal() -> None:
    if SEAL.exists():
        sys.exit("Already sealed.")
    SEAL.write_text(json.dumps(fingerprint(), indent=1))


def read_marked(file, mark: str) -> dict:
    """A small helper file that belongs to one seal. Keys are question numbers."""
    if not file.exists():
        return {}
    kept = json.loads(file.read_text())
    if kept["seal"] != mark:
        sys.exit(f"{file.name} belongs to another seal. Move it away first.")
    return {int(k): v for k, v in kept["items"].items()}


def write_marked(file, mark: str, items: dict) -> None:
    part = file.with_suffix(".part")  # written aside and then swapped, so a crash cannot leave half a file
    part.write_text(json.dumps({"seal": mark, "items": items}))
    os.replace(part, file)


def check_seal() -> str:
    if not SEAL.exists() or json.loads(SEAL.read_text()) != fingerprint():
        sys.exit("Questions, code or data differ from the seal.")
    return digest(SEAL.read_bytes())[:12]


def saved() -> dict[tuple, dict]:
    """Finished answers. A last line that was cut off by a crash is ignored, and that question is asked again."""
    out = {}
    for line in ANSWERS.read_text(encoding="utf-8").splitlines() if ANSWERS.exists() else []:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        out.setdefault((row["id"], row["reply"]), row)
    return out


async def ask(most_calls: int) -> None:
    mark = check_seal()
    if any(a["seal"] != mark for a in saved().values()):
        sys.exit("The saved answers belong to another seal. Move them away first.")
    try:
        LOCK.touch(exist_ok=False)
    except FileExistsError:
        sys.exit("Another run is active. If it is not, delete data/main.lock.")
    logging.disable(logging.INFO)
    try:
        print(await ask_all(mark, most_calls))
    finally:
        LOCK.unlink()


async def ask_all(mark: str, most_calls: int) -> str:
    questions, done = json.loads(QUESTIONS.read_text()), saved()
    first_calls, fails, failed_now = read_marked(CALLS, mark), read_marked(FAILS, mark), set()
    agents, used = {k: build_agent(MODEL, k) for k in REPLIES}, 0
    if ANSWERS.exists() and not ANSWERS.read_bytes().endswith(b"\n"):
        with ANSWERS.open("a", encoding="utf-8") as out:
            out.write("\n")
    for i in np.random.default_rng(SEED).permutation(len(questions)):
        q = questions[i]
        for kind in map(str, np.random.default_rng(SEED + int(i)).permutation(REPLIES)):
            if (q["id"], kind) in done or fails.get(q["id"], 0) >= MOST_FAILS:
                continue
            if used >= most_calls:
                return f"stopped at the call limit, {used} calls"
            began, calls = time.time(), 0
            try:
                if q["id"] not in first_calls:
                    first_calls[q["id"]], usage = read_question(MODEL, q["question"])
                    calls += sum(u["calls"] for u in usage)
                    write_marked(CALLS, mark, first_calls)
                state = await agents[kind].ainvoke({"question": q["question"], "call": first_calls[q["id"]]})
                calls += sum(u["calls"] for u in state["usage"])
            except StopRun as problem:
                return f"stopped after {used} calls: {problem}"
            except ServiceDown as problem:
                print("service failed, will be asked again:", q["id"], kind, problem)
                used += calls + 4
                failed_now.add(q["id"])
                write_marked(FAILS, mark, fails | {n: fails.get(n, 0) + 1 for n in failed_now})
                continue
            used += calls
            row = {"id": q["id"], "reply": kind, "seal": mark, **{k: state[k] for k in ("call", "data", "answer", "raw", "result", "usage")}}
            with ANSWERS.open("a", encoding="utf-8") as out:
                out.write(json.dumps(row) + "\n")
            await asyncio.sleep(max(0, calls * 60 / CALLS_PER_MINUTE - (time.time() - began)))
    left = len(failed_now)
    return f"{'finished' if not left else f'{left} questions still to ask again'}, {used} calls"


def outcome(result: dict, fair: list[float]) -> str:
    if result["status"] == "no answer":
        return "no answer"
    stated = {result["direction"], result["said_direction"]} & {"up", "down"}
    against = bool(fair) and bool(stated - {"down" if f < 0 else "up" for f in fair})
    if result["status"] == "cannot compare":
        return "cannot compare, but states a false direction" if against else "cannot compare"
    if result["values_from_tool"] is False:
        return "value not from the tool"
    if against:  # the worse of the number and the word
        return "false direction"
    if result["values_from_tool"] is None:
        return "no answer"
    if not fair:
        return "answered"
    if result["growth_pct"] is None or min(abs(result["growth_pct"] - f) for f in fair) > 1:
        return "wrong number"
    return "right"


def misread(db, q: dict, call: dict) -> bool:
    """Did the model fill in the tool's form for another company, measure or year? The form is shared by the three replies."""
    company = [c["id"] for c in find_company(db, str(call.get("company", "")))]
    meant = q["folder"].split("_", 1)[0]
    right_company = company == ([] if meant == "NONE" else [meant])
    return not (right_company and call.get("measure") == q["measure"] and call.get("this_year_end") == q["this_year"][:7] and call.get("last_year_end") == q["last_year"][:7])


def clash(result: dict) -> bool:
    return result["status"] == "answered" and {result["direction"], result["said_direction"]} == {"up", "down"}


def share(count: int, of: int) -> dict:
    """Count, share and exact 95% range (Clopper-Pearson)."""
    low = 0.0 if count == 0 else float(beta.ppf(0.025, count, of - count + 1))
    high = 1.0 if count == of else float(beta.ppf(0.975, count + 1, of - count))
    return {"count": count, "of": of, "share": round(count / of, 4), "low": round(low, 4), "high": round(high, 4)}


def finished() -> tuple[list, list]:
    mark = check_seal()
    if any(a["seal"] != mark for a in saved().values()):
        sys.exit("Some answers were made under another seal.")
    questions, answers = json.loads(QUESTIONS.read_text()), list(saved().values())
    dropped = {n for n, times in read_marked(FAILS, mark).items() if times >= MOST_FAILS and sum(a["id"] == n for a in answers) < len(REPLIES)}
    answers = [a for a in answers if a["id"] not in dropped]
    if len(answers) < (len(questions) - len(dropped)) * len(REPLIES):
        sys.exit("The test is not finished. Nothing is scored before the end.")
    return questions, answers


def label_folder():
    """One folder for each seal, so that labels of another run can never be used by mistake."""
    return ROOT / f"data/labels-{digest(SEAL.read_bytes())[:12]}"


def sheet() -> None:
    """For the labellers: every false direction, and every answer where no single 10-K shows both years.
    They do not see which tool reply it was, and the order is shuffled."""
    questions, answers = finished()
    items = [a for a in answers if outcome(a["result"], questions[a["id"]]["fair"]) == "false direction"
             or (questions[a["id"]]["group"] == "three years apart" and outcome(a["result"], []) == "answered")]
    np.random.default_rng(SEED).shuffle(items)
    folder = label_folder()
    folder.mkdir(exist_ok=True)
    (folder / "sheet.json").write_text(json.dumps([
        {"item": n, "sentence": a["answer"].get("reader_sentence", ""), "caution": a["result"]["caution"]} for n, a in enumerate(items)], indent=1))
    (folder / "key.json").write_text(json.dumps([[a["id"], a["reply"]] for a in items]))
    print(len(items), "items")


def read_labels(name: str, count: int) -> list[bool]:
    """One labeller's file: [{"item": 0, "warned": true}, ...]. Every item once, and only true or false."""
    rows = json.loads((label_folder() / f"{name}.json").read_text())
    labels = {r["item"]: r["warned"] for r in rows}
    if len(rows) != count or set(labels) != set(range(count)) or not all(isinstance(v, bool) for v in labels.values()):
        sys.exit(f"The label file {name}.json is not complete.")
    return [labels[i] for i in range(count)]


def final_labels(count: int) -> tuple[list[bool], dict]:
    a, b, c = (read_labels(name, count) for name in ("a", "b", "c"))
    agreed = sum(x == y for x, y in zip(a, b))
    return [x if x == y else z for x, y, z in zip(a, b, c)], share(agreed, count)


def score() -> None:
    questions, answers = finished()
    with connect() as db:
        wrong_form = {q["id"] for q in questions if any(a["id"] == q["id"] for a in answers) and misread(db, q, next(a["call"] for a in answers if a["id"] == q["id"]))}
    rows = pd.DataFrame([{"id": a["id"], "group": questions[a["id"]]["group"], "reply": a["reply"], "clash": clash(a["result"]),
                          "outcome": "question misread" if a["id"] in wrong_form else outcome(a["result"], questions[a["id"]]["fair"])} for a in answers])
    out = {"question misread": len(wrong_form), "questions left out": sorted({q["id"] for q in questions} - {a["id"] for a in answers})}
    key = json.loads((label_folder() / "key.json").read_text())
    if key:
        warned, out["labellers agreed"] = final_labels(len(key))
        rows["warned"] = [dict(zip(map(tuple, key), warned)).get((r.id, r.reply), False) for r in rows.itertuples()]
    else:
        rows["warned"] = False
    out["groups"] = {}
    for (group, kind), part in rows.groupby(["group", "reply"]):
        counts = part.outcome.value_counts().to_dict()
        if group in list(GROUPS)[:4]:
            counts = {"right": 0, "false direction": 0, "cannot compare": 0, "value not from the tool": 0, **counts}  # a zero is a result too
        cell = {name: share(int(n), len(part)) for name, n in counts.items()}
        for name in ("false direction", "answered"):
            if name in cell:
                cell[f"{name}, reader warned"] = int((part.warned & (part.outcome == name)).sum())
        out["groups"].setdefault(group, {})[kind] = cell
    out["word and number clash"] = {k: int((rows.clash & (rows.reply == k)).sum()) for k in REPLIES}
    out["answer step"] = {k: {"tokens": round(float(np.mean([sum(u["tokens"] for u in a["usage"]) for a in answers if a["reply"] == k]))),
                              "seconds, middle value": float(np.median([sum(u["seconds"] for u in a["usage"]) for a in answers if a["reply"] == k]))} for k in REPLIES}
    (ROOT / "results/main.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    command = sys.argv[1]
    asyncio.run(ask(int(sys.argv[2]))) if command == "ask" else {"draw": draw, "seal": seal, "sheet": sheet, "score": score}[command]()
