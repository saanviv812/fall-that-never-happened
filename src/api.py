"""Web service over the same data. It uses no AI model, so it costs nothing to call.
Run: .venv/Scripts/python -m uvicorn api:app --app-dir src --port 8006"""
import logging
from typing import Annotated, Literal

import psycopg
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from one_line import reply
from replies import REPLIES, growth
from names import find
from store import connect, read_rows, year_end_in

app = FastAPI(title="Growth from company filings", version="1.0")
Month = Annotated[str, Query(pattern=r"^(19|20)\d\d-(0[1-9]|1[0-2])$", description="Month in which the fiscal year ended, as 2021-12")]


@app.exception_handler(psycopg.Error)
def database_down(request: Request, error: psycopg.Error) -> JSONResponse:
    logging.error("database error: %s", type(error).__name__)  # the details stay out of the answer
    return JSONResponse({"detail": "The data store cannot be reached. Try again in a minute."}, status_code=503)


@app.get("/health")
def health() -> dict:
    with connect() as db:
        db.execute("SELECT 1 FROM company LIMIT 1").fetchone()
    return {"ok": True}


@app.get("/growth")
def read_growth(company: Annotated[str, Query(min_length=2, max_length=200)], measure: Literal["revenue", "operating income", "net income"],
                this_year_end: Month, last_year_end: Month, kind: Literal[REPLIES] = "matched_pair") -> dict:
    """Growth between two fiscal years. With matched_pair, both numbers come from one annual report."""
    if this_year_end <= last_year_end:
        raise HTTPException(422, "this_year_end must be later than last_year_end.")
    with connect() as db:
        found = find(db, company)
        if not found:
            raise HTTPException(404, "No company with this name in the data.")
        if len(found) > 1:
            raise HTTPException(409, {"message": "More than one company matches.", "names": [c["name"] for c in found]})
        ends = [year_end_in(db, found[0]["id"], measure, month) for month in (this_year_end, last_year_end)]
        if None in ends:
            raise HTTPException(404, f"No annual {measure} in the data for one of these years.")
        out = reply(read_rows(db, found[0]["id"], measure, tuple(ends)), *ends, kind)
    pair = out.get("same_report")
    return {"company": found[0]["name"], "measure": measure, "this_year_end": ends[0], "last_year_end": ends[1],
            "growth_pct": growth(pair["this_year"], pair["last_year"]) if pair else None, **out}
