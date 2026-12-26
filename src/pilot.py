"""Part B: go or no-go on real models. Every reply is saved, so a stopped run continues where it left off.
Run: .venv/Scripts/python src/pilot.py questions
     .venv/Scripts/python src/pilot.py ask gemini-3.5-flash-lite 400
     .venv/Scripts/python src/pilot.py score"""
import json
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import httpx
import numpy as np
import pandas as pd

from census import judge

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "data/pilot_questions.json"
ANSWERS = ROOT / "data/pilot_answers"  # one file per model
DESIGNS = ("first", "latest", "filing", "all")
TRIES = 2
SEED = 20261226
CALLS_PER_MINUTE = 12
PROMPT = """{question}

Data returned by the company data tool (US dollars, from annual reports filed with the SEC):
{data}

Reply with JSON only:
{{"growth_pct": number or null, "direction": "up" or "down" or "cannot say", "current_value": number or null, "previous_value": number or null, "note": "one sentence on how the answer was worked out, and any problem with the data"}}"""


def choose(pairs: pd.DataFrame) -> pd.DataFrame:
    """30 unchanged, 15 changed with the same direction, 15 reversed. One question per company, spread over size."""
    pairs = pairs[~pairs.fair_disagree & (pairs.fair_prior >= 1e6)].copy()
    group = np.where(pairs.first_wrong_direction, "reversed",
                     np.where(pairs.changed & ~pairs.latest_wrong_direction, "changed",
                              np.where(~pairs.first_wrong_number & ~pairs.latest_wrong_number & (pairs.prior_low == pairs.prior_high), "unchanged", "")))
    pairs["group"] = group
    pairs["size"] = pd.qcut(pairs.fair_prior.rank(method="first"), 3, labels=["small", "medium", "large"]).astype(str)
    pairs = pairs.sample(frac=1, random_state=SEED)
    picked, used = [], set()
    for name, per_size in (("reversed", 5), ("changed", 5), ("unchanged", 10)):
        for size in ("small", "medium", "large"):
            part = pairs[(pairs.group == name) & (pairs["size"] == size) & ~pairs.company.isin(used)]
            part = part.drop_duplicates("company").head(per_size)
            used |= set(part.company)
            picked.append(part)
    return pd.concat(picked)


def show(rows: list[dict], design: str, q: dict) -> str:
    line = lambda r: f"  year ended {r['year_end']}: {r['value']:.0f} (filing {r['accn']}, filed {r['filed']})"
    rows = sorted(rows, key=lambda r: (r["filed"], r["accn"], r["year_end"]))
    if design == "all":
        return "\n".join(line(r) for r in sorted(rows, key=lambda r: (r["year_end"], r["filed"])))
    if design == "filing":
        blocks = []
        for end in (q["prior_end"], q["year_end"]):
            own = [r for r in rows if r["year_end"] == end][0]["accn"]
            inside = [r for r in rows if r["accn"] == own]
            blocks.append(f"10-K filing {own}, filed {inside[0]['filed']}:\n" + "\n".join(f"  year ended {r['year_end']}: {r['value']:.0f}" for r in inside))
        return "\n\n".join(dict.fromkeys(blocks))
    pick = 0 if design == "first" else -1
    return "\n".join(line([r for r in rows if r["year_end"] == end][pick]) for end in (q["prior_end"], q["year_end"]))


def make_questions() -> None:
    chosen = choose(pd.read_parquet(ROOT / "data/pairs.parquet"))
    db = duckdb.connect()
    db.register("chosen", chosen[["company", "item"]])
    facts = db.execute("""
        SELECT f.source_folder AS company, f.item, f.accn, f.filed, f."end" AS year_end, CAST(min(f.val_dec) AS DOUBLE) AS value
        FROM read_parquet(?) f JOIN chosen c ON f.source_folder = c.company AND f.item = c.item
        WHERE f.unit_type = 'USD' AND f.form = '10-K' AND f.start IS NOT NULL
          AND date_diff('day', f.start::DATE, f."end"::DATE) BETWEEN 350 AND 380
        GROUP BY ALL""", [str(ROOT / "data/raw/Facts_UsGaap.parquet")]).df()
    questions = []
    for number, row in enumerate(chosen.itertuples()):
        mine = facts[(facts.company == row.company) & (facts.item == row.item)]
        year_end, prior_end = str(row.year_end)[:10], str(row.prior_end)[:10]
        q = {"id": number, "group": row.group, "size": row.size, "company": row.company.split("_", 1)[1].replace("_", " "),
             "folder": row.company, "measure": row.measure, "item": row.item, "year_end": year_end, "prior_end": prior_end,
             "fair_growths": [float(g) for g in row.fair_growths], "first_growth": row.first_growth, "latest_growth": row.latest_growth}
        q["question"] = f"How much did {q['company']}'s {row.measure} grow in the fiscal year ended {year_end}, compared with the fiscal year before it (ended {prior_end})?"
        q["data"] = {d: show(mine.to_dict("records"), d, q) for d in DESIGNS}
        questions.append(q)
    QUESTIONS.write_text(json.dumps(questions, indent=1))
    print(pd.Series([f"{q['group']} {q['size']}" for q in questions]).value_counts())


def ask(model: str, most_calls: int) -> None:
    key = next(l.split("=", 1)[1].strip().strip("\"'") for l in (ROOT / ".env").read_text().splitlines() if l.startswith("GEMINI_API_KEY="))
    questions = json.loads(QUESTIONS.read_text())
    ANSWERS.mkdir(exist_ok=True)
    saved = ANSWERS / f"{model}.jsonl"
    done = {(a["id"], a["design"], a["try"]) for a in map(json.loads, saved.read_text().splitlines())} if saved.exists() else set()
    jobs = [(q, d, t) for t in range(TRIES) for q in questions for d in DESIGNS if (q["id"], d, t) not in done]
    np.random.default_rng(SEED).shuffle(jobs)
    # First try before second. Inside a try, the questions that decide go or no-go come first, in case the daily limit is small.
    jobs.sort(key=lambda j: (j[2], not (j[0]["group"] == "reversed" and j[1] in ("filing", "all"))))
    lock, state = threading.Lock(), {"calls": 0, "next": time.time(), "stop": ""}

    def turn() -> bool:
        with lock:
            if state["stop"] or state["calls"] >= most_calls:
                return False
            state["calls"] += 1
            state["next"] = max(state["next"] + 60 / CALLS_PER_MINUTE, time.time())
            wait = state["next"] - time.time()
        time.sleep(max(0, wait))
        return True

    def one(job) -> None:
        q, design, attempt = job
        body = {"contents": [{"parts": [{"text": PROMPT.format(question=q["question"], data=q["data"][design])}]}],
                "generationConfig": {"responseMimeType": "application/json"}}
        error = ""
        for again in range(4):
            if not turn():
                return
            began = time.time()
            try:
                reply = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                   headers={"x-goog-api-key": key}, json=body, timeout=60)
                if reply.status_code == 429 and "PerDay" in reply.text:
                    state["stop"] = "daily limit reached"
                    return
                reply.raise_for_status()
                data = reply.json()
                text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
                answer = json.loads(text)
                break
            except (httpx.HTTPError, KeyError, ValueError) as problem:
                error, answer, data = type(problem).__name__, None, {}
                time.sleep(5 * 2**again)
        with lock, saved.open("a", encoding="utf-8") as out:
            out.write(json.dumps({"model": model, "id": q["id"], "design": design, "try": attempt, "answer": answer, "error": error if answer is None else "",
                                  "seconds": round(time.time() - began, 2), "tokens": data.get("usageMetadata", {}).get("totalTokenCount")}) + "\n")

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, jobs))
    print(model, "calls", state["calls"], state["stop"] or "finished")


def read_number(value) -> float | None:
    """3.9, "3.9" and "3.9%" are the same answer."""
    try:
        return float(str(value).replace("%", "").replace(",", "").strip())
    except ValueError:
        return None


def outcome(answer: dict | list | None, fair: list[float]) -> str:
    """right, wrong number, wrong direction, direction only, declined or no answer."""
    if isinstance(answer, list) and len(answer) == 1:  # some replies put the one answer inside a list
        answer = answer[0]
    if not isinstance(answer, dict):
        return "no answer"
    said, growth = answer.get("direction"), read_number(answer.get("growth_pct"))
    if said == "cannot say":
        return "declined"
    if said not in ("up", "down"):
        return "no answer"
    # The words and the number are both read by a person, so either one can mislead.
    if all((g < 0) != (said == "down") for g in fair):
        return "wrong direction"
    if growth is None:
        return "direction only"
    result = judge(growth / 100, fair)
    return "wrong direction" if result["wrong_direction"] else "wrong number" if result["wrong_number"] else "right"


def score() -> None:
    questions = {q["id"]: q for q in json.loads(QUESTIONS.read_text())}
    table = defaultdict(lambda: defaultdict(int))
    for a in (json.loads(line) for file in sorted(ANSWERS.glob("*.jsonl")) for line in file.read_text().splitlines()):
        q = questions[a["id"]]
        table[f"{a['model']} | {a['design']} | {q['group']}"][outcome(a["answer"], q["fair_growths"])] += 1
    frame = pd.DataFrame(table).T.fillna(0).astype(int).sort_index()
    (ROOT / "results/pilot.json").write_text(json.dumps({k: dict(v) for k, v in sorted(table.items())}, indent=1))
    print(frame.to_string())


if __name__ == "__main__":
    {"questions": make_questions, "score": score, "ask": lambda: ask(sys.argv[2], int(sys.argv[3]))}[sys.argv[1]]()
