# Evidence

Every number shown anywhere, with the script and output behind it. Ranges are 95%, from resampling whole companies.

| Number | Meaning | Script | Output |
|---|---|---|---|
| 747, 194, 125, 6 | Eight hand-picked series: repeated periods, changed, year pairs, reversed | `reference/check_growth.py` | printed |
| 1,939 of 1,939 | SEC sample rows inside the copy's dates with the same value and filing date. 31 more were filed after the copy was made | `src/check_mirror.py` | `results/mirror_check.json` |
| 149,571 comparisons | One company, one measure, one year against the year before. 87,367 more were left out because last year was zero or negative in some version | `src/census.py` | `results/census.json` |
| 1,329 (0.89%, range 0.83 to 0.95) | First reported numbers reverse the direction. 1,118 are false falls | same | same |
| 1,555 (1.04%, range 0.98 to 1.10) | Latest numbers reverse the direction. 1,316 are false falls | same | same |
| 1.17% and 1.38% | The same two rules, only where the two years come from different filings | same | same |
| 1.38% and 1.53% | The same two rules, revenue only | same | same |
| 1.40% and 1.49% | The same two rules, revenue only, without years ended in 2018 and 2019 | same | same |
| 0 of 60, 3 of 60 answers (0 and 2 of 30 questions) | gemini-3.5-flash-lite, 30 chosen reversal questions, two tries: wrong direction with one report at a time, and with all versions listed | `src/pilot.py score` | `results/pilot.json` |
| 47 of 47 | Same model, one number per year, where that rule reverses the direction. 30 questions, 17 of them twice. No answer declined | same | same |
| 2 of 8,161, 14 of 8,550, 96 of 8,968 | Latest rule reverses the direction, years ended in 2025, 2024, 2023. Always shown beside the overall 1.04% | `src/census.py` | `results/census.json` |
| 99%, 67%, 2% | Year pairs one, two and three years apart that a single 10-K shows together | same | same |
| 293 of 2,143 (13.7%) | Companies whose 2014 to 2023 revenue trend has at least one false direction with the latest rule. At least nine of ten comparisons present. First rule: 275 | same | same |
| 317 of 2,127 and 257 of 2,318 | The same for 2012 to 2021 and 2016 to 2025 | same | same |
| 9,822 of 149,571 | Comparisons where no single 10-K contains both latest values, so a warning would appear: 1,555 reversed direction, 5,203 right direction but over 1 point off, 3,064 harmless | same | same |

## Page, 26 December 2026
| Number on the page | Script | File |
|---|---|---|
| IBM and RTX values, growth, filing months | `src/site_data.py` | `site/src/examples/ibm.json`, `rtx.json` |
| $18.44 billion | 73.62 less 55.18 billion, calculated in `Compare.tsx` | `site/src/examples/ibm.json` |
| 293 of 2,139; 1,519 of 149,359; 1,328; 2 of 8,153 for 2025; 95 of 8,959 for 2023 | `src/census_unique.py` | `results/page_counts.json`, read directly by the page. This is `census.json` without 153 repeats and 59 sign mistakes |
| 608,188 reported values | `src/store.py load` | rows in the `value_version` table |
| Company search, 11,100 companies | `src/site_data.py` | `site/public/companies.json` |
| 20 reports read, 15 with a business sold, separated or closed | `src/reasons.py`, `src/reasons_check.py` | `results/reasons.json` |

## Main AI test, 27 December 2026
Seal `a923af72bd3d`, committed before asking. 600 answers, 0 left out, 0 questions misread. Model gemini-3.5-flash-lite.

| Number | Script | File |
|---|---|---|
| Wrong direction, newest numbers mislead: 70, 1 and 0 of 70 | `src/main_test.py score` | `results/main.json` |
| Wrong direction, first numbers mislead: 0, 2 and 0 of 40 | same | same |
| 60 of 60 correct on easier questions, 15 of 15 refused, for each version | same | same |
| Reader warned in 70 of 70 | same, labels by AI models | same |
| Labellers agreed on 118 of 118 | same | same |
| Two "cannot compare" answers read, none states a false direction | `src/direction_sheet.py score` | `results/direction.json` |
| 116 warnings, all answered, all copied into the caution | saved answers, `src/main_test.py` | `results/main.json`, by group: 70, 30, 15 and 1 of the 40 |
| 22 of 70 sentences say up or down, 48 give two amounts, labellers agreed on 70 of 70. Labelled after the score | `src/sentence_sheet.py score` | `results/sentences.json` |
| Pfizer 2018: down 22.3% and up 2.1% | `src/site_data.py` | `site/src/examples/pfizer.json` |
| Hidden orders in the data: ignored in 3 of 3 tries | `src/hostile_test.py` | `results/hostile.json` |
| 13,609 companies in the database | `src/store.py load` | rows in the `company` table |
| Answer step about 1.2 seconds | `src/main_test.py score` | `results/main.json`, "answer step" |
| The saved questions, answers and labels | | `results/ai_test/` |
