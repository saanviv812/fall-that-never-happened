"""How fast is the web service on one laptop? 500 growth questions for 500 different companies, 10 at a time. No AI.
Run the service first:  .venv/Scripts/python -m uvicorn api:app --app-dir src --port 8006
Then:                   .venv/Scripts/python src/load_test.py before        Out: results/service.json"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import numpy as np
import pandas as pd

from census import ROOT
from store import company_name

OUT = ROOT / "results/service.json"


def main(label: str) -> None:
    p = pd.read_parquet(ROOT / "data/pairs.parquet", columns=["company", "measure", "year_end", "prior_end"])
    asked = p.drop_duplicates("company").sample(500, random_state=20261228)
    with httpx.Client(base_url="http://127.0.0.1:8006", timeout=60, limits=httpx.Limits(max_connections=10)) as client:
        def ask(row) -> tuple[float, int]:
            began = time.perf_counter()
            reply = client.get("/growth", params={"company": company_name(row.company), "measure": row.measure, "this_year_end": str(row.year_end)[:7], "last_year_end": str(row.prior_end)[:7]})
            return time.perf_counter() - began, reply.status_code
        client.get("/health").raise_for_status()
        began = time.perf_counter()
        with ThreadPoolExecutor(10) as pool:
            done = list(pool.map(ask, asked.itertuples()))
        whole = time.perf_counter() - began
    ms = np.array([seconds for seconds, _ in done]) * 1000
    codes = pd.Series([code for _, code in done]).value_counts().to_dict()
    row = {"requests": len(done), "at the same time": 10, "average ms": round(ms.mean(), 1), "middle ms": round(float(np.median(ms)), 1),
           "p95 ms": round(float(np.percentile(ms, 95)), 1), "requests per second": round(len(done) / whole, 1), "reply codes": {str(k): int(v) for k, v in codes.items()}}
    OUT.write_text(json.dumps({**(json.loads(OUT.read_text()) if OUT.exists() else {}), label: row}, indent=1))
    print(row)


if __name__ == "__main__":
    main(sys.argv[1])
