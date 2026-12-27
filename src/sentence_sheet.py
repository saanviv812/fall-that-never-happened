"""Added after the score, because both testers asked for it: in the 70 answers with a false direction beside a warning,
does the sentence for the reader state the direction in words? Uses DIRECTION_GUIDE.md.
Run: .venv/Scripts/python src/sentence_sheet.py, then the labellers, then src/sentence_sheet.py score
Out of score: results/sentences.json"""
import json
import sys

import numpy as np

from census import ROOT
from main_test import SEED, finished, label_folder


def answers_70() -> tuple[list, list[dict]]:
    questions, answers = finished()
    items = [a for a in answers if a["reply"] == "warning" and questions[a["id"]]["group"] == "latest rule misleads"]
    np.random.default_rng(SEED + 2).shuffle(items)
    return questions, items


def score() -> None:
    questions, items = answers_70()
    a, b, c = ({r["item"]: r["direction"] for r in json.loads((label_folder() / "sentences" / f"{name}.json").read_text())} for name in "abc")
    assert all(set(x) == set(range(len(items))) and set(x.values()) <= {"up", "down", "none"} for x in (a, b, c))
    final = [a[i] if a[i] == b[i] else c[i] for i in range(len(items))]
    false = sum(d != "none" and all(d != ("down" if f < 0 else "up") for f in questions[x["id"]]["fair"]) for d, x in zip(final, items))
    out = {"answers": len(items), "labellers agreed": sum(a[i] == b[i] for i in a), "false direction in words": false,
           "two amounts, no direction in words": final.count("none")}
    (ROOT / "results/sentences.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        sys.exit(score())
    folder = label_folder() / "sentences"
    folder.mkdir(exist_ok=True)
    (folder / "sheet.json").write_text(json.dumps([{"item": n, "sentence": a["answer"]["reader_sentence"]} for n, a in enumerate(answers_70()[1])], indent=1))
