"""Second labelling job from TEST_PLAN.md: does a "cannot compare" answer still state a direction in its sentence?
Run: .venv/Scripts/python src/direction_sheet.py, then the labellers, then src/direction_sheet.py score
Out of score: results/direction.json"""
import json
import sys

import numpy as np

from census import ROOT
from main_test import SEED, finished, label_folder


def cannot_compare() -> list[dict]:
    """Every "cannot compare" answer in the four groups with an answer key, shuffled."""
    questions, answers = finished()
    groups = {"three years apart", "not in the data"}
    items = [a for a in answers if a["result"]["status"] == "cannot compare" and questions[a["id"]]["group"] not in groups]
    np.random.default_rng(SEED + 1).shuffle(items)
    return items


def score() -> None:
    folder = label_folder() / "direction"
    questions, _ = finished()
    key = json.loads((folder / "key.json").read_text())
    a, b, c = ({r["item"]: r["direction"] for r in json.loads((folder / f"{name}.json").read_text())} for name in "abc")
    final = [a[i] if a[i] == b[i] else c[i] for i in range(len(key))]
    false = sum(d != "none" and all(d != ("down" if f < 0 else "up") for f in questions[number]["fair"]) for d, (number, _) in zip(final, key))
    out = {"cannot compare answers read": len(key), "labellers agreed": sum(a[i] == b[i] for i in range(len(key))), "state a false direction": false}
    (ROOT / "results/direction.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    folder = label_folder() / "direction"
    if sys.argv[1:] == ["score"]:
        sys.exit(score())
    items = cannot_compare()
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sheet.json").write_text(json.dumps([{"item": n, "sentence": a["answer"].get("reader_sentence", "")} for n, a in enumerate(items)], indent=1))
    (folder / "key.json").write_text(json.dumps([[a["id"], a["reply"]] for a in items]))
    print(len(items), "items")
