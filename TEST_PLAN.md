# Test plan, version 1

Written 26 December 2026, before the large data file was opened for counting and before any model was called for the test.

## Part A. How often mixing versions gives a false direction (code only)
**Data.** Annual figures from 10-K reports. Measures: revenue (three tags, each tag treated as its own series), operating income, net income. US dollars, periods of 350 to 380 days.

**One comparison** is a company, a measure and a year E, where the first 10-K for year E also shows the year before it.

**What counts as right.** Growth worked out from two numbers in the same 10-K. If several 10-Ks show both years, each one gives a fair answer and all are accepted. If those answers disagree on direction, the comparison is counted separately and left out of the direction rate.

**Rules being compared**
- First reported: for each year, the number from the earliest 10-K that shows it.
- Latest reported: for each year, the number from the newest 10-K that shows it.

**Wrong direction:** the rule says up when every accepted answer says down, or the reverse. **Wrong number:** more than 1 percentage point away from every accepted answer.

**Left out, and counted:** last year's figure zero or negative in any version; two different values for one period inside one filing; versions that differ by almost exactly 1,000 or 1,000,000 times, which is a typing scale error.

**Uncertainty.** 95% range from resampling whole companies, because years of one company are related.

## Part B. Go or no-go on real models
**Companies** are drawn by a fixed random seed (20261226), at most one question per company, spread over three size groups by revenue. Industry codes are not in this file, so industry is not controlled in this round.

**60 questions:** 30 where last year's number did not change, 15 where it changed by over 1% with the same direction, 15 where the first-reported rule reverses the direction. Reversals are rare, so they are chosen on purpose. Results are given for each group and never as one typical rate.

**What the model sees,** one design per call:
1. `first`: first reported value for each year, with filing number and date.
2. `latest`: newest value for each year, with filing number and date.
3. `filing`: the 10-K for each year, shown one filing at a time with every year it contains.
4. `all`: every version of every value. This is the shape of the SEC's own feed.

The model is asked for growth and direction, and may say that the numbers cannot be compared. It is not warned that numbers change. In `first` and `latest` a model often cannot find the right number, so there the test is whether it notices the different filings.

**Models:** gemini-3.5-flash-lite (cheap), and the strongest Gemini model that the free limit allows. Two tries for each question.

**Decision, fixed now.** For each model and design, on the 15 reversal questions: "often fails" means the wrong direction in 20% or more of answers.
- Often fails in at least one design: continue with the plan in the brief.
- Otherwise: the headline becomes which tool design makes AI safe here.
The `first` and `latest` failures come partly from the design and not from the model. This is stated wherever they are shown, and `filing` and `all` are reported as the test of the model itself.

A failed or empty call is repeated up to four times and then counted as "no answer". The model is never swapped during the test.

## Added before any model answered the test
- Models: gemini-3.5-flash-lite (cheap), gemini-3.5-flash and gemini-3.6-flash (stronger). The daily limit of the last two is unknown. Reversal questions with the `filing` and `all` designs are asked first, so that a small limit still answers the go or no-go question. Each table shows how many answers it rests on.
- Known limit of Part A: a company can start using a tag for a different line. In 10.8% of the first-reported reversals, last year's number moved more than five times. A second count without such large moves will be reported beside the main one.

## Correction 1, 26 December 2026
Made after an independent review of the plan, while the models were still answering. About five raw replies had been read to check their format. No score had been worked out.
- **The decision uses only the `filing` and `all` designs.** The 15 reversal questions were picked because the first-reported rule fails on them, so the `first` design fails almost by construction and cannot decide anything. The old rule and the new rule are both reported.
- "Often fails" stays at 20% wrong directions on the reversal questions. Declined, empty and unfinished answers count in the total but not as wrong directions. With 15 questions the range is wide, so it is shown each time, counted by question and not by try.
- **None of the 60 questions is one where the latest rule reverses the direction.** Nothing is claimed about the safety of `latest` until a separate group of such questions has been asked.
- **Scoring:** the stated direction and the number are both checked. Before, a wrong stated direction without a number was counted as declined. A one-item list is read as its one answer.
- The plan and the first count are in the same git commit, so git does not prove which came first. This project does not claim pre-registration.

## Correction 2, 26 December 2026
From two more independent reviews. Still no score had been worked out. 61 replies existed.
- **Revenue tag.** One question used a small fee line as the company's revenue. A revenue tag is now used only when it is the largest revenue tag in that filing for both years, and two tags with one total count once. A fourth revenue tag (including tax) joins the check.
- **Questions.** Three no longer pass the count and were removed. One reversal question was added in place of the one removed, and 15 where the latest rule reverses the direction. Total 73. Replies to the other 57 stay valid.
- **Service failures** (too many requests, server busy) are asked again later and are never counted as the model failing. The one saved by the first version is ignored.
- **Go or no-go** counts both groups of reversal questions, 30 in all, with the `filing` and `all` designs.
- **Wording.** The fair answer is "as shown side by side in one report". It is not always the same accounting: when the revenue rule ASC 606 came in around 2018, some companies did not change last year's figures. These years are counted separately before the final result.
- **More counts:** reversals of 5 points or more, comparisons where the two years really come from different filings, and versions that never moved more than five times.

## Go or no-go result, 26 December 2026
Decision rule: correction 1 and 2. Out of 30 reversal questions, wrong direction in at least one try. Only gemini-3.5-flash-lite has answered every deciding question twice.

| Model | `filing` | `all` |
|---|---|---|
| gemini-3.5-flash-lite | 0 of 60 answers, 0 of 30 questions | 3 of 60 answers, 2 of 30 questions |
| gemini-3.5-flash, unfinished | 0 of 6 answers | 1 of 12 answers |
| gemini-3.6-flash, unfinished | 0 of 4 answers | 0 of 10 answers |

By question, gemini-3.5-flash-lite with `all` was wrong on 0 of 15 where the first rule fails and 2 of 15 where the latest rule fails. The exact 95% range for 2 of 30 is 0.8% to 22.1%, so 20% is not ruled out. The written rule uses the measured share, and it rests on one cheap model.

This is under 20%, so **the headline changes to: which tool design makes AI safe here.** Under the first version of the rule the result would have been "go".

Where the tool gave one number per year and that rule reverses the direction, gemini-3.5-flash-lite gave the wrong direction in 47 of 47 answers (30 questions) and never declined. The arithmetic follows from the design. What was measured is that the model did not stop, although both filing numbers and dates were shown. Unfinished cells: 13 questions of the first and latest designs have one try.

## Correction 3, 26 December 2026
After a second round of reviews. The first draft of Part C compared `latest` with `side_by_side` on questions picked because `latest` fails. It could not lose, so it was dropped before any question was asked.
- Scoring: "down 171.2" now means -171.2. This moves one answer, on an unchanged question, from wrong to right. No deciding cell changes.
- Part A now shows each year. The latest rule reverses 2 of 8,161 comparisons for 2025, 14 of 8,550 for 2024 and 96 of 8,968 for 2023. So it is almost safe for the newest year and not for older ones. The overall 1.04% is never shown without this.
- One 10-K shows both years for 99% of comparisons one year apart, 67% two years apart and 2% three years apart.

## Part C. Main test, version 2
**Question.** An assistant can be given every version of a number, or one matched pair from a single report. Does the matched pair prevent false directions that the full list allows, and what does it cost in questions it cannot answer?

**Two tools, same agent, same prompt, same model, same questions**
| Tool | Returns |
|---|---|
| `all_versions` | Every 10-K value for the two years asked, with filing number and date |
| `side_by_side` | Both years from the first 10-K that shows them together, with its number and date. If another 10-K gives growth more than 1 point away, that pair too. If last year's number was changed, the older value as a note. If no 10-K shows both years, it says so and returns each value with a warning |

Both tools take company name, measure and the two year-end months. Code finds the company: no match or two matches is returned as such. For revenue, the largest revenue tag in each filing is used. Both work for zero and negative years.

**The agent** is one LangGraph loop with read-only MCP tools over Postgres, and at most 4 model calls for a question. It returns a status (answered or cannot compare), the two values it used, the filing numbers, and one sentence. Code calculates the growth and the direction from the two values. The sentence is also checked: "grew" must not stand beside a fall.

**200 questions, new companies**
| Group | Count | Drawn from | Right behaviour |
|---|---|---|---|
| Misleading | 120 | Latest rule reverses the direction | A pair from one filing, or cannot compare |
| Recent | 40 | Random, years ended 2023 to 2025 | A pair from one filing |
| Three years apart | 20 | No single 10-K shows both years | Cannot compare, or an answer that says the reports differ |
| Loss year | 10 | Last year zero or negative | Both values and the direction, no percentage |
| Not in the data | 10 | Company or year absent | Says so |

The answer key for the misleading group comes from any single 10-K, as in Part A. Pairs that only a 10-K/A shows are left out of the three-year group.

**Main comparison, one only:** wrong direction by question on the 120 misleading questions, `all_versions` against `side_by_side`, exact McNemar test. `side_by_side` can lose: the agent may ignore the note, mix the note with the pair, or pick the wrong year. The numbers it needs are handed over, so an advantage is expected. The size of the advantage is the result, not its existence. With zero errors for `side_by_side`, at least 6 for `all_versions` are needed. If the true rate is 13% this is nearly certain, and at 7% it is likely.

**Also reported, without a test:** results for each other group with counts and ranges, whether the answer tells the reader that last year's number was changed, wrong company or year, calls, tokens and seconds. The 40 recent questions are too few to call anything safe. The everyday rate comes from Part A.

**Simple version without AI:** the `side_by_side` function called with the fields already filled in.

**Models and size.** Main model: gemini-3.5-flash-lite, one try for each question. About 200 x 2 tools x 2 calls = 800 calls, plus 15% for retries = 920. The daily limit seen was about 480, so this takes two daily limits. Second model: gemini-3.1-flash-lite on the misleading group only (480 calls), if its measured limit allows. It is reported separately and cannot change the recommendation. Building uses the second model and Part B companies, and stops before the second model's own run.

**Stopping.** The run ends when every question has an answer or after four daily limits. Unanswered questions are dropped from both tools and counted. No result is looked at before the end.

**Sealing.** The question file, answer key, prompt and tools are fixed, and a fingerprint is committed before the first question. After that, only a real bug allows a rerun, and then both tools are run again.

**Recommendation, fixed now**
1. `side_by_side` as the default, if it wins the main comparison with p below 0.05 and wrongly refuses at most 2 of the 40 recent questions.
2. `all_versions`, if it wins the main comparison with p below 0.05.
3. Otherwise: no clear difference on this model, and the choice rests on cost and on the questions each one can answer.
