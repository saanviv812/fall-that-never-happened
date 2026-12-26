"""The company data as one read-only MCP tool. Any assistant that speaks MCP can connect.
Run: .venv/Scripts/python src/server.py            (matched pairs, over stdio)"""
import sys
from typing import Literal

import psycopg
from mcp.server.mcpserver import MCPServer

from replies import REPLIES, reply
from store import connect, find_company, read_rows, year_end_in

Month = str  # "2021-12"


def build(kind: str) -> MCPServer:
    if kind not in REPLIES:
        raise ValueError(f"unknown reply {kind}")
    server = MCPServer("company-filings", version="1.0")

    # The description is the same for all three replies, so the assistant's first step does not depend on them
    @server.tool()
    def get_two_years(company: str, measure: Literal["revenue", "operating income", "net income"],
                      this_year_end: Month, last_year_end: Month) -> dict:
        """Annual values in US dollars from a company's 10-K reports for two fiscal years, to work out growth.
        company: the name as given in the question. this_year_end and last_year_end: month in which each fiscal year ended, as YYYY-MM."""
        try:
            return look_up(company, measure, this_year_end, last_year_end)
        except psycopg.Error:  # said in one fixed form, so that nobody takes it for an answer about the company
            return {"outage": True, "message": "The data store cannot be reached."}

    def look_up(company: str, measure: str, this_year_end: str, last_year_end: str) -> dict:
        with connect() as db:
            found = find_company(db, company[:200])
            if not found:
                return {"found": False, "message": "No company with this name in the data."}
            if len(found) > 1:
                return {"found": False, "message": "More than one company matches.", "names": [c["name"] for c in found]}
            ends = [year_end_in(db, found[0]["id"], measure, month) for month in (this_year_end, last_year_end)]
            missing = [m for m, end in zip((this_year_end, last_year_end), ends) if end is None]
            if missing:
                return {"found": False, "message": f"No annual {measure} in the data for the year ended {' or '.join(missing)}."}
            rows = read_rows(db, found[0]["id"], measure, tuple(ends))
        return {"company": found[0]["name"], "measure": measure, "this_year_end": ends[0], "last_year_end": ends[1], **reply(rows, *ends, kind)}

    return server


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "matched_pair").run()
