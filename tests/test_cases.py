"""Questions that went wrong once. src/v2/held.py add puts them here, so the same mistake cannot return quietly."""
import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from v2.agent import build_agent

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[c["question"][:50] for c in CASES])
def test_case(case):
    forms = iter(case["forms"])

    async def tool(name, form):
        return case["replies"][name + json.dumps(form, sort_keys=True)]

    state = asyncio.run(build_agent(lambda *_: next(forms), tool, case["numbers"].get).ainvoke({"question": case["question"]}))
    assert case["right"] in state["text"]
