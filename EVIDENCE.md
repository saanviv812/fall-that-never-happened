# Evidence

Every number shown anywhere, with the script and output behind it.

| Number | Meaning | Script | Output |
|---|---|---|---|
| 747, 194, 125, 6 | Eight hand-picked series: repeated periods, changed, year pairs, reversed | `reference/check_growth.py` | printed |
| 1,939 of 1,939 | SEC sample rows inside the copy's dates with the same value and filing date. 31 more were filed after the copy was made | `src/check_mirror.py` | `results/mirror_check.json` |
| 155,294 comparisons | One company, one measure, one year against the year before | `src/census.py` | `results/census.json` |
| 1,449 (0.93%, range 0.87 to 1.00) | First reported numbers reverse the direction | same | same |
| 1,616 (1.04%, range 0.97 to 1.11) | Latest numbers reverse the direction | same | same |
| 1,411 of 6,900 (20.4%, range 19.4 to 21.5) | First reported, where last year's number changed by over 1%. Never compare with the latest rule: this group is defined by the first rule's own error | same | same |
