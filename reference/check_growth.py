"""Reproduce the starting numbers for Project 6. Run: python check_growth.py
sec_sample.csv: eight company series copied from data.sec.gov on 24 December 2026."""
import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("sec_sample.csv"), encoding="utf-8")))
periods, yearly = defaultdict(list), defaultdict(lambda: defaultdict(list))
for r in rows:
    r["value"] = int(r["value"])
    periods[(r["company"], r["measure"], r["start"], r["end"])].append(r)
    days = (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days
    if 350 <= days <= 380 and r["form"].startswith("10-K"):
        yearly[(r["company"], r["measure"])][r["end"]].append((r["filed"], r["accession"], r["value"]))

repeated = [v for v in periods.values() if len({r["accession"] for r in v}) > 1]
changed = [v for v in repeated if len({r["value"] for r in v}) > 1]
print(f"{len(repeated)} periods appear in more than one filing, {len(changed)} have a changed number")

pairs = flips = 0
for (company, measure), years in yearly.items():
    ends = sorted(years)
    for before, now in zip(ends, ends[1:]):
        if not 350 <= (date.fromisoformat(now) - date.fromisoformat(before)).days <= 380:
            continue
        _, filing, new_value = min(years[now])           # first report of this year
        old_first = min(years[before])[2]                # first report of last year
        same_filing = [v for _, a, v in years[before] if a == filing]  # last year, as shown in this year's report
        if not same_filing or old_first <= 0 or same_filing[0] <= 0:
            continue
        mixed, fair = new_value / old_first - 1, new_value / same_filing[0] - 1
        pairs += 1
        if (mixed < 0) != (fair < 0):
            flips += 1
            print(f"  {company} {measure} {now[:4]}: mixed {mixed:+.1%}, like for like {fair:+.1%}")
print(f"{pairs} year pairs checked, direction reversed in {flips}")
