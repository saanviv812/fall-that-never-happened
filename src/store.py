"""Postgres store with every version of every annual number.
Run: .venv/Scripts/python src/store.py load"""
import os
import re
import sys

import duckdb
import psycopg
from psycopg import sql

from census import MEASURES, ROOT, SQL  # the same table as the count, so both use one definition

TABLES = """
DROP TABLE IF EXISTS value_version, company;
CREATE TABLE company (id text PRIMARY KEY, name text NOT NULL);
CREATE TABLE value_version (
    company_id text NOT NULL REFERENCES company, measure text NOT NULL, tag text NOT NULL,
    year_end date NOT NULL, value numeric NOT NULL, filing text NOT NULL, filed date NOT NULL,
    PRIMARY KEY (company_id, tag, year_end, filing));
CREATE INDEX ON company (upper(name));
"""


def setting(name: str) -> str:
    """From the environment, or from .env."""
    if name in os.environ:
        return os.environ[name]
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise KeyError(f"{name} is missing. See .env.example")


def connect(reader: bool = True) -> psycopg.Connection:
    """The agent only ever gets the reader account, which can select and nothing else."""
    user, key = ("reader", "DB_READER_PASSWORD") if reader else ("postgres", "DB_PASSWORD")
    return psycopg.connect(host="127.0.0.1", port=5436, dbname="filings", user=user, password=setting(key), connect_timeout=5)


def company_name(folder: str) -> str:
    """CIK0000051143_INTERNATIONAL_BUSINESS_MACHINES_CORP -> INTERNATIONAL BUSINESS MACHINES CORP"""
    return re.sub(r"\s+", " ", folder.split("_", 1)[1].replace("_", " ")).strip()


def load() -> None:
    source = duckdb.connect()
    source.execute(SQL.strip().split(";", 1)[0], {"file": str(ROOT / "data/raw/Facts_UsGaap.parquet"), "items": list(MEASURES)})
    companies = [r[0] for r in source.execute("SELECT DISTINCT company FROM annual ORDER BY 1").fetchall()]
    with connect(reader=False) as db, db.cursor() as cur:
        cur.execute(TABLES)
        with cur.copy("COPY company FROM STDIN") as copy:
            for folder in companies:
                copy.write_row((folder.split("_", 1)[0], company_name(folder)))
        rows = source.execute("SELECT company, item, year_end, value, accn, filed FROM annual WHERE versions_in_filing = 1")
        with cur.copy("COPY value_version (company_id, measure, tag, year_end, value, filing, filed) FROM STDIN") as copy:
            while batch := rows.fetchmany(50_000):
                for folder, tag, end, value, filing, filed in batch:
                    copy.write_row((folder.split("_", 1)[0], MEASURES[tag], tag, end, value, filing, filed))
        cur.execute("DO $$ BEGIN CREATE ROLE reader LOGIN; EXCEPTION WHEN duplicate_object THEN NULL; END $$")
        cur.execute(sql.SQL("ALTER ROLE reader PASSWORD {}").format(setting("DB_READER_PASSWORD")))
        cur.execute("GRANT SELECT ON company, value_version TO reader")
        cur.execute("ANALYZE")
        for table in ("company", "value_version"):
            print(table, cur.execute(f"SELECT count(*) FROM {table}").fetchone()[0])


def find_company(db: psycopg.Connection, name: str) -> list[dict]:
    """Exact name first. If there is none, names that begin with the text, at most five."""
    clean = re.sub(r"[^A-Z0-9 ]+", " ", name.upper())
    clean = re.sub(r"\s+", " ", clean).strip()
    if not clean:
        return []
    rows = db.execute("SELECT id, name FROM company WHERE upper(name) = %s", (clean,)).fetchall()
    rows = rows or db.execute("SELECT id, name FROM company WHERE upper(name) LIKE %s ORDER BY name LIMIT 5", (clean + " %",)).fetchall()
    return [{"id": i, "name": n} for i, n in rows]


def year_end_in(db: psycopg.Connection, company_id: str, measure: str, month: str) -> str | None:
    """The company's year end inside a month such as 2021-12. None if there is none, or if the text is not a month."""
    if not re.fullmatch(r"(19|20)\d\d-(0[1-9]|1[0-2])", month):
        return None
    row = db.execute("""SELECT max(year_end)::text FROM value_version WHERE company_id = %s AND measure = %s
        AND date_trunc('month', year_end) = %s::date""", (company_id, measure, month + "-01")).fetchone()
    return row[0]


def read_rows(db: psycopg.Connection, company_id: str, measure: str, year_ends: tuple[str, str]) -> list[dict]:
    rows = db.execute("""SELECT tag, filing, filed::text, year_end::text, value::float8 FROM value_version
        WHERE company_id = %s AND measure = %s AND year_end = ANY(%s::date[])""", (company_id, measure, list(year_ends))).fetchall()
    return [dict(zip(("tag", "accn", "filed", "year_end", "value"), row)) for row in rows]


if __name__ == "__main__":
    {"load": load}[sys.argv[1]]()
