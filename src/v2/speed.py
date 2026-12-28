"""Where does the time go, and does prompt caching help? 30 questions, three ways to call the same AI.
    speed.py ask      about 8 minutes, because the free key allows few calls a minute. Continues where it stopped
    speed.py score    results/speed.json
The plan is in TEST_PLAN.md, "Speed test"."""
import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx
import numpy as np

import agent as first
from census import ROOT
from store import setting
from v2 import agent as second
from v2.compare import GAP, PRICE_IN, PRICE_OUT, QUESTIONS, RUPEES, right

ANSWERS, OUT = ROOT / "results/speed_answers.jsonl", ROOT / "results/speed.json"
PRICE_CACHED = PRICE_IN * 0.1  # 90% off for tokens from the prompt cache, Google's caching page, read on 28 December 2026
WAYS = ("new connection", "open connection", "long prompt with caching")
GROUPS = ("first numbers mislead", "everyday words")


def long_guide() -> str:
    """Rules and worked examples that are the same in every request. The companies are invented, so no test question is helped."""
    months = {"January": "01", "March": "03", "June": "06", "September": "09", "December": "12"}
    measures = ("revenue", "operating income", "net income")
    names = [f"{a} {b}" for a in ("Example North", "Example South", "Example East", "Example West", "Example Hill", "Example Lake", "Example Bay", "Example Park", "Example Field") for b in ("Foods Inc", "Motors Corp", "Energy Co", "Software Inc", "Retail Group", "Health Corp", "Steel Co")]
    lines = ["Here are worked examples. The year ends are always the month in which the financial year ended. The company is copied from the question."]
    for i, name in enumerate(names):
        month, number = list(months.items())[i % 5]
        year, measure = 2012 + i % 12, measures[i % 3]
        lines.append(f"Question: How much did {name}'s {measure} grow in the fiscal year ended {month} {year}, compared with the fiscal year ended {month} {year - 1}?\n"
                     f'Form: get_two_years(company="{name}", measure="{measure}", this_year_end="{year}-{number}", last_year_end="{year - 1}-{number}")')
    return "\n\n".join(lines)


class Caller:
    """Fills in the form in one of the three ways, and records time and tokens."""
    def __init__(self, way: str):
        self.way, self.calls = way, []
        self.client = None if way == "new connection" else httpx.Client(timeout=60, limits=httpx.Limits(keepalive_expiry=300))

    def __call__(self, question: str, forms: list, reason: str | None) -> dict:
        text = question if not reason else f"{question}\n\nYour last form was {json.dumps(forms[-1])}. It was sent back: {reason}\nFill in the form again for the same question."
        role = first.ROLE + ("\n\n" + long_guide() if self.way == WAYS[2] else "")
        body = {"systemInstruction": {"parts": [{"text": role}]}, "contents": [{"role": "user", "parts": [{"text": text}]}],
                "tools": [second.FORM], "toolConfig": {"functionCallingConfig": {"mode": "ANY"}}}
        wait = Caller.last + GAP - time.time()
        time.sleep(max(wait, 0))
        second.spend_call()
        Caller.last = began = time.time()
        reply = (self.client or httpx).post(first.URL.format(second.MODEL), headers={"x-goog-api-key": setting("GEMINI_API_KEY")}, json=body, timeout=60)
        seconds = time.time() - began
        reply.raise_for_status()
        used = reply.json()["usageMetadata"]
        self.calls.append({"seconds": seconds, "pause": max(wait, 0), "in": used["promptTokenCount"], "cached": used.get("cachedContentTokenCount", 0),
                           "out": used.get("candidatesTokenCount", 0) + used.get("thoughtsTokenCount", 0)})
        call = next((p["functionCall"] for p in reply.json()["candidates"][0]["content"]["parts"] if "functionCall" in p), {})
        return {"not_covered": True} if call.get("name") == "not_covered" else call.get("args") or {}

    last = 0.0


def ask() -> None:
    questions = [q for q in json.loads(QUESTIONS.read_text(encoding="utf-8")) if q["group"] in GROUPS]
    done = {(r["id"], r["way"]) for r in map(json.loads, ANSWERS.read_text(encoding="utf-8").splitlines())} if ANSWERS.exists() else set()
    callers = {way: Caller(way) for way in WAYS}
    for caller in callers.values():  # one question that is not counted, so each way starts warm
        caller("How much did Example Coast Inc's revenue grow in 2020?", [], None)
    with ANSWERS.open("a", encoding="utf-8") as file:
        for i, q in enumerate(questions):
            for way in WAYS[i % 3:] + WAYS[:i % 3]:  # no way always goes first
                if (q["id"], way) in done:
                    continue
                caller = callers[way]
                caller.calls = []
                began = time.time()
                try:
                    state = asyncio.run(second.build_agent(fill=caller).ainvoke({"question": q["question"]}))
                except httpx.HTTPError as problem:  # not saved, so the next run asks it again
                    print(q["id"], way, getattr(getattr(problem, "response", None), "status_code", type(problem).__name__), flush=True)
                    continue
                total = time.time() - began - sum(c["pause"] for c in caller.calls)
                file.write(json.dumps({"id": q["id"], "way": way, "seconds": round(total, 3), "calls": caller.calls, "right": right(q, state["text"])}) + "\n")
                file.flush()
    print("finished", len(ANSWERS.read_text(encoding="utf-8").splitlines()))


def score() -> None:
    rows = [json.loads(line) for line in ANSWERS.read_text(encoding="utf-8").splitlines()]
    out = {"questions": len({r["id"] for r in rows}), "model": second.MODEL, "price": {"in": PRICE_IN, "cached": PRICE_CACHED, "out": PRICE_OUT}}
    for way in WAYS:
        mine = [r for r in rows if r["way"] == way]
        calls = [c for r in mine for c in r["calls"]]
        seconds, model = [r["seconds"] for r in mine], [sum(c["seconds"] for c in r["calls"]) for r in mine]
        sent, cached, made = (sum(c[k] for c in calls) for k in ("in", "cached", "out"))
        cost = lambda saved: ((sent - saved) * PRICE_IN + saved * PRICE_CACHED + made * PRICE_OUT) / 1e6 / len(mine) * 1000
        out[way] = {"answers": len(mine), "right": sum(r["right"] for r in mine), "average seconds": round(float(np.mean(seconds)), 2), "middle seconds": round(float(np.median(seconds)), 2),
                    "p95 seconds": round(float(np.percentile(seconds, 95)), 2), "share of time in the AI call": round(sum(model) / sum(seconds), 3), "AI calls": len(calls),
                    "input tokens for a call": round(sent / len(calls)), "input tokens from the prompt cache": cached, "share from the prompt cache": round(cached / sent, 3), "calls with a cache hit": sum(c["cached"] > 0 for c in calls),
                    "dollars per 1,000 questions": round(cost(cached), 4), "dollars per 1,000 without the cache discount": round(cost(0), 4), "rupees per 1,000 questions": round(cost(cached) * RUPEES, 1)}
    # what prompt caching could give at best: the examples always come from the cache, at Google's price for cached tokens
    short, long = out[WAYS[1]], out[WAYS[2]]
    fixed = long["input tokens for a call"] - short["input tokens for a call"]
    best = long["dollars per 1,000 without the cache discount"] - fixed * long["AI calls"] / long["answers"] * (PRICE_IN - PRICE_CACHED) / 1000
    out["long prompt, calculated with every example from the cache"] = {"dollars per 1,000 questions": round(best, 4)}
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"ask": ask, "score": score}[sys.argv[1]]()
