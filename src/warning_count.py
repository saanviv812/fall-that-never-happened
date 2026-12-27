"""How often the tool gave a warning, and what the model did with it.
Run: .venv/Scripts/python src/warning_count.py   Out: results/warnings.json"""
import json

from census import ROOT


def count(answers: list[dict]) -> dict:
    seen = [a for a in answers if a["reply"] == "warning" and a["data"].get("warning")]
    return {"appeared": len(seen), "answered": sum(a["result"]["status"] == "answered" for a in seen),
            "copied word for word": sum(a["result"]["caution"] == a["data"]["warning"] for a in seen)}


if __name__ == "__main__":
    lines = (ROOT / "results/ai_test/main_answers.jsonl").read_text(encoding="utf-8").splitlines()
    out = count([json.loads(line) for line in lines if line])
    (ROOT / "results/warnings.json").write_text(json.dumps(out, indent=1))
    print(out)
