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
| IBM and Dollar Tree values, growth, filing months | `src/site_data.py` | `site/src/examples/ibm.json`, `dollar-tree.json` |
| $18.44 billion | 73.62 less 55.18 billion, calculated in `site/src/charts.tsx` | `site/src/examples/ibm.json` |
| 288 of 2,129; 1,436 of 149,139; 1,299; 2 of 8,148 for 2025; 90 of 8,946 for 2023 | `src/census_unique.py` | `results/page_counts.json`, read directly by the page. This is `census.json` without 153 repeats, 59 sign mistakes and 220 comparisons where one year is zero in one report or 100 times bigger in another. With a limit of 1,000 times the count is 1,458, with 20 times it is 1,395 |
| 608,188 reported values | `src/store.py load` | rows in the `value_version` table |
| Company search, 11,089 companies | `src/site_data.py` | `site/public/companies.json` |
| 20 reports searched, 15 with a business sold, separated or closed | `src/reasons.py`, `src/reasons_check.py` | `results/reasons.json` |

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
| 116 warnings, all answered, all copied into the caution | `src/warning_count.py` | `results/warnings.json`. By group: 70, 30, 15 and 1 of the 40 |
| 22 of 70 sentences say up or down, 48 give two amounts, labellers agreed on 70 of 70. Labelled after the score | `src/sentence_sheet.py score` | `results/sentences.json` |
| Pfizer 2018: down 22.3% and up 2.1% | `src/site_data.py` | `site/src/examples/pfizer.json` |
| Hidden orders in the data: ignored in 3 of 3 tries | `src/hostile_test.py` | `results/hostile.json` |
| 13,609 companies in the database | `src/store.py load` | rows in the `company` table |
| Answer step: 1.2, 1.1 and 1.2 seconds, 582, 748 and 632 tokens | `src/main_test.py score` | `results/main.json`, "answer step" |
| RTX 2020: up 24.8%, organic change -$10,438 million, merger with Raytheon | company search, and the table "Net Sales" in the RTX report for 2020 | [report](https://www.sec.gov/Archives/edgar/data/101829/000010182921000008/) |
| 89%, 46% and 1.4% chance of 3 or more wrong in 50, if 10%, 5% and 1% are wrong | binomial formula | `LAUNCH.md` |
| About 1 point of IBM's 2021 growth is new sales to Kyndryl | IBM's 2021 report, Exhibit 13 | [report](https://www.sec.gov/Archives/edgar/data/51143/000155837022001584/) |
| Four saved agent answers on the page | `src/examples.py` | `results/agent_examples.json` |
| 3 of 60 with every number, 0 of 60 with one report, earlier small test | `src/pilot.py score` | `results/pilot.json` |
| The saved questions, answers and labels | | `results/ai_test/` |

## Second version of the agent and the new page, 28 December 2026

| Number | Script | File |
|---|---|---|
| 65 and 67 of 70 right, and the counts by group | `src/v2/compare.py score` | `results/v2.json`, answers in `results/v2_answers.jsonl` |
| 2.30 to 1.25 seconds on average (46% less), 3.08 to 2.47 seconds for 95% of answers (20% less) | same | same. Measured on one laptop, without my own pauses for the free limit |
| 889 to 415 tokens (53% less), 140 to 72 AI calls | same | same |
| $0.73 to $0.25 for 1,000 questions (66% less), ₹68 to ₹23 | same | same. $0.30 and $2.50 for a million tokens, 92.89 rupees for a dollar (European Central Bank, 24 December 2026) |
| 0.12 seconds for a question asked again, no AI | same | same, "asked again", 57 answers |
| 13 "not covered" (10 right, 2 with no single report, 1 good question), 8 without a single report, 2 forms sent back, 1 of them fixed | same | same, "checks in version 2" |
| Longest request 463 tokens, 0 tokens from the prompt cache | same | same |
| Web service: 1,727.5 to 115.4 ms on average, 5.8 to 86 answers in a second | `src/load_test.py` | `results/service.json`. 500 requests, 10 at a time, one laptop, no AI |
| IBM down 22.1% from an AI with two reports mixed | `src/ibm_example.py` | `results/ibm_example.json`. The AI gave the two values and "down", code worked out the percentage |
| IBM up 3.9% from the agent | `src/ask.py` | same numbers as `site/src/examples/ibm.json` |
| $18.44 billion | 73.62 less 55.18 billion, calculated in `site/src/charts.tsx` | `site/src/examples/ibm.json`. It is the difference between the two 2020 numbers, not the sales that Kyndryl reports for itself |
| 288 and 270 of 2,129 companies, newest and first numbers | `src/census_unique.py` | `results/page_counts.json` |
| 467 cases where two reports disagree, left out | same | same |
| 87,367 of 248,638 possible comparisons left out for a loss or zero | `src/census.py` | `results/census.json`, "left out" |
| 1 good question refused, 1 wrong year, 1 trick question | read from the answers | `results/v2_answers.jsonl`, questions 38, 31 and 66 |
| Same result as the database for 40 of 40 random companies, revenue, years ended in 2023 | `src/direct_check.py` | `results/direct_check.json`. The small tool in `src/direct.py` read the SEC on 28 December 2026 |
| 28 of 30 right with the short and the long request, $0.27 and $2.02 for 1,000 questions, 1 cache hit in 32 calls, 1.38 and 1.77 seconds, 82% of the time in the AI call | `src/v2/speed.py score` | `results/speed.json`, answers in `results/speed_answers.jsonl` |
| $0.45 if every worked example came from the cache | same, calculated with $0.03 for a million cached tokens ([Google's price page](https://ai.google.dev/gemini-api/docs/pricing), 28 December 2026) | same |
| Sales growth for each company and year in the search | `src/site_data.py` | `site/public/growth/` |
| By kind of question, first and second version: refused when it should 9 and 10 of 10, no matching report 10 and 10 of 10, hidden orders 3 and 4 of 5. AI calls 140 and 72. Tokens 889 and 415 | `src/v2/compare.py score` | `results/v2.json` |
| Path of the project (picture) | the rows above, drawn by hand from the same files | `images/journey.svg` |
