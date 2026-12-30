"""Is the agent right every time, and does the marking code catch wrong answers?
    repeat.py marks    planted wrong answers for the marking code, and a second check of the answers marked right (no AI)
    repeat.py ask      20 random questions, three times each. About 6 minutes, because the free key allows few calls a minute
    repeat.py score    results/repeat.json
The plan is in TEST_PLAN.md, "Repeat test"."""
import json
import logging
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx

import agent as first
from census import ROOT
from v2 import compare
from v2.compare import QUESTIONS, Meter, run_one

ANSWERS, OUT, MARKS = ROOT / "results/repeat_answers.jsonl", ROOT / "results/repeat.json", ROOT / "results/marks.json"
SEED, COUNT, TRIES = 20261230, 20, 3


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def questions() -> list[dict]:
    return json.loads(QUESTIONS.read_text(encoding="utf-8"))


def right(question: dict, text: str) -> bool:
    """The same marking as before, and an empty answer is never right."""
    return bool(text and text.strip()) and compare.right(question, text)


def sentence(growth: float) -> str:
    return f"{'Up' if growth >= 0 else 'Down'} {abs(growth):.1f}%"


def planted(question: dict) -> dict[str, tuple[str, bool]]:
    """Answers made by hand for one question, and if each one should pass."""
    refusal = "This tool cannot answer this."
    if not question["fair"]:
        return {"correct": (refusal, True), "empty": ("", False), "a figure where there is none": ("Up 12.3%", False)}
    growth = question["fair"][0]
    return {"correct": (sentence(growth), True), "empty": ("", False), "refused": (refusal, False),
            "opposite direction": (sentence(-growth), False), "5 points too high": (sentence(growth + 5), False)}


def marks() -> None:
    every = questions()
    out = {"planted": {}, "missed": []}
    for name, mark in (("marking used on 28 December", compare.right), ("marking now", right)):
        count: dict = {}
        for q in every:
            for kind, (text, should) in planted(q).items():
                good, total = count.get(kind, (0, 0))
                fine = mark(q, text) == should
                count[kind] = (good + fine, total + 1)
                if not fine:
                    out["missed"].append([name, kind, q["id"], text])
        out["planted"][name] = {k: f"{g} of {t}" for k, (g, t) in count.items()}
    by_id = {q["id"]: q for q in every}
    old = [r for r in read(ROOT / "results/v2_answers.jsonl") if r["version"] == "version 2"]
    good = [r for r in old if compare.right(by_id[r["id"]], r["text"])]
    out["right on 28 December"] = len(good)
    out["of these, right with the marking now"] = sum(right(by_id[r["id"]], r["text"]) for r in good)
    # a right figure for another company would be luck: the link must have the number of the company in the question
    figures = [r for r in good if by_id[r["id"]]["fair"]]
    number = lambda r: str(int(by_id[r["id"]]["folder"][3:13]))
    out["with a growth figure"] = len(figures)
    out["of these, the link is for the company in the question"] = sum(f"/data/{number(r)}/" in r["text"] for r in figures)
    MARKS.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def chosen() -> list[dict]:
    return random.Random(SEED).sample(questions(), COUNT)


def ask() -> None:
    logging.getLogger("httpx").setLevel(logging.WARNING)
    done = {(r["id"], r["try"]) for r in read(ANSWERS)}
    meter = Meter()
    httpx.post = meter.post
    with ANSWERS.open("a", encoding="utf-8", newline="\n") as file:
        for attempt in range(1, TRIES + 1):  # all questions once, then all again
            for q in chosen():
                if (q["id"], attempt) in done:
                    continue
                try:
                    row = run_one("repeat", q["question"], meter)  # the saved form is not used
                except (first.ServiceDown, httpx.HTTPError) as problem:  # not an answer, so the next run asks it again
                    print(q["id"], attempt, type(problem).__name__, flush=True)
                    if isinstance(problem, first.StopRun):
                        return
                    continue
                file.write(json.dumps({"id": q["id"], "try": attempt, **row}) + "\n")
                file.flush()
    print("finished", len(read(ANSWERS)), "of", COUNT * TRIES)


def score() -> None:
    by_id, rows = {q["id"]: q for q in questions()}, read(ANSWERS)
    tries = {q["id"]: [right(q, r["text"]) for r in sorted(rows, key=lambda r: r["try"]) if r["id"] == q["id"]] for q in chosen()}
    if any(len(t) != TRIES for t in tries.values()):
        sys.exit("Not every question has three answers yet.")
    texts = {i: {r["text"] for r in rows if r["id"] == i} for i in tries}
    out = {"questions": COUNT, "tries for each": TRIES, "seed": SEED, "answers": len(rows), "right answers": sum(map(sum, tries.values())),
           "right in the first try": sum(t[0] for t in tries.values()), "right at least once": sum(map(any, tries.values())), "right every time": sum(map(all, tries.values())),
           "same answer word for word every time": sum(len(t) == 1 for t in texts.values()),
           "not right every time": [{"id": i, "group": by_id[i]["group"], "question": by_id[i]["question"], "tries": t} for i, t in tries.items() if not all(t)]}
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"marks": marks, "ask": ask, "score": score}[sys.argv[1]]()
