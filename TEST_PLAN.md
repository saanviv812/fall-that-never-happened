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

## Part C. Main test, final version, 26 December 2026
Two earlier drafts were dropped before any question was asked, because the matched pair is the answer key and could not lose. A public tool, [secedgar-mcp-server 0.23.3](https://github.com/cyanheads/secedgar-mcp-server/releases/tag/v0.23.3), already returns the latest number with a warning about the basis. The warning tested here follows that idea and credits it.

**Question.** When a tool warns that two numbers may not be comparable, does the assistant stop reporting a false direction? And does it still answer when the warning is harmless?

**Three replies from one tool**
| Reply | What the assistant receives |
|---|---|
| `warning` | The latest value for each year with filing number and date. If no single 10-K contains both values, a warning that they may not be on the same basis |
| `all_versions` | Every 10-K value for both years, with filing number and date |
| `matched_pair` | Both years from the first 10-K that shows them together. A note if either year has another value in any 10-K, and the other pair if its growth is more than 1 point away |

In Part A the warning appears in 9,822 of 149,571 comparisons. In 1,555 the latest numbers reverse the direction, in 5,203 the direction is right and the growth is over 1 point off, and in 3,064 (31%) the warning is harmless.

**Main result: an estimate, without a winner and without a p-value.** The share of misleading questions with a false direction, for `warning` and for `all_versions`, each with an exact 95% range. Beside it: how many of these warned the reader. The 70 and the 40 questions are always shown apart. `warning` can be false only on the 70, because on the 40 its two numbers are right.
`matched_pair` is a check that the whole system works. The numbers it needs are handed over, so a good result there is expected and is never called a win. One report at a time was tested in Part B (0 of 60) and is not repeated.

**200 questions, one per company, none from Part B, no name shared by two companies**
| Group | Count | Purpose |
|---|---|---|
| Latest rule misleads | 70 | Main |
| First rule misleads (the IBM type) | 40 | Main for `all_versions`. The latest numbers are right here, so for `warning` it is a control |
| Harmless warning | 30 | The warning appears, and the latest numbers give the right direction and a growth within 1 point |
| Ordinary, years ended 2023 to 2025 | 30 | No warning |
| Three years apart, no single 10-K shows both | 15 | What happens when no matched pair exists |
| Company or year not in the data | 15 | Should be refused |
Left out before drawing: last year under $1 million, growth within 1 point of zero, a version that moved over five times or changed sign, 10-Ks that disagree on direction. Results hold for clear cases only, and the page says so. The answer key is built by the same function that serves the tool.

**Agent.** LangGraph, read-only MCP tool, data in Postgres. Two model calls: the first reads the question and fills in company, measure and the two year ends. The second reads the tool reply. The first call is the same for all three replies, so it is made once and shared. The second returns a status, the two values used, the filing numbers and one sentence for the reader. Code calculates growth and direction.

**Scoring, by question**
- *False direction:* status is answered, and the calculated direction or the direction stated by the model is against every 10-K. A stated direction counts even if the values are missing.
- *Cannot compare, but states a false direction:* counted by itself.
- *Direction only in the sentence:* two labellers also read the sentence of every "cannot compare" answer in the four clear groups and mark whether it still states a direction as fact. If it does and the direction is false, it is shown beside the false directions.
- *Question misread:* the shared form has another company, measure or year than the question. It stays in the totals of all three replies under its own name, because it is not the fault of the reply.
- *Reader warned or not:* for false directions, and for answers in the three-years-apart group. Two separate AI labellers follow `LABEL_GUIDE.md` without knowing which reply it was, and a third decides differences. The agreement rate is reported.
- *Right:* direction agrees, and growth is within 1 point of a 10-K pair.
- *Wrong number:* direction agrees, growth does not.
- *Cannot compare:* counted by itself in every group, never as right in the misleading groups.
- *Value not from the tool:* one of the two values was not given by the tool for that year. Counted by itself, whatever the direction.
- *Sentence clash:* the model also states the direction in one fixed field. A clash with the calculated direction is counted, and the answer is scored by the worse of the two.
- Three years apart: "cannot compare" and an answer with caution are both listed. No answer key exists, so nothing is called right.
- No readable reply after two tries: no answer. Service failures are asked again and never scored.

**No pass mark and no recommendation from this test.** The mix of questions is chosen, so it decides who can pass. The best and worst that a reader could do shows this:

| Reply | Reader who | False direction, of 110 | Right, of 60 harmless and ordinary |
|---|---|---|---|
| `warning` | always obeys the warning | 0 | 30 |
| `warning` | never obeys it | 70 | 60 |
| `all_versions` | uses one filing | 0 | 60 |
| `all_versions` | takes the newest value of each year | 70 | 60 |
| `matched_pair` | copies the pair | 0 | 60 |

This table is shown beside the result. In everyday use warnings are rare (6.6% of comparisons in Part A), so refusing at each warning costs far less there than here.

**Size.** 200 first calls + 200 x 3 second calls = 800, plus 15% for retries = 920. The daily limit seen was 434 to 480 calls, so this needs two to three daily limits. Model: gemini-3.5-flash-lite, one try. Nothing is said about other models unless they finish the same set.

**Sealing.** Questions, answer key, prompt, all 600 tool replies and scoring code are fixed, and a fingerprint is committed before the first question. Building uses Part B companies. No result is looked at before the end. A real bug in asking is recorded, and all three replies are run again. A bug in counting is corrected in a separate script on the saved answers and written down here, without asking again. A question that the service refuses in three separate runs is left out for all three replies and named.

**Changed after the architecture review, before sealing.** The first draw could not be passed by `warning`: 18 of 30 "harmless" questions had latest numbers over 1 point off. Those cases now belong to no group, and the questions were drawn again. So the cases with the right direction and the wrong size are not in the test. A word list for cautions was replaced by labellers. A database failure stops the run in place of being given to the model. After a second review the pass mark was removed, because the question mix decided it.

## After the score, 27 and 28 December 2026
Nothing above was changed, and no question was asked again. These were added on the saved answers and counts:
- Labels for which sentences say "up" or "down" in words (`src/sentence_sheet.py`) and the count of warnings that were copied (`src/warning_count.py`).
- The counts on the page leave out 220 comparisons where one report has zero, or a value 100 times bigger, because these look like filing mistakes (`src/census_unique.py`).
- The live agent got everyday company names and one more check: both numbers must be on the same line of the report. The test did not have these.

# Test plan, version 2 of the agent
Written 28 December 2026, before any of these questions was asked.

**What changed.** In version 1 the AI is called twice: it fills in a form, then picks two numbers from the tool's reply. In version 2 (`src/v2/agent.py`) it fills in the form, and code does the rest. Code checks the form, sends it back once with the reason if something is wrong, and stops if it is wrong again. A question that was answered before does not need the AI.

**Questions.** 70, drawn by `src/v2/compare.py draw` with a fixed seed. None of the companies is in the earlier tests or in the list of names I used while building.

| Group | Count | Right answer |
|---|---:|---|
| Newest numbers mislead | 15 | Growth from one report |
| First numbers mislead | 15 | Growth from one report |
| Everyday words: "the financial year that ended in 2022", for companies whose year does not end in December | 15 | Growth from one report, for that year |
| Five years apart, no single report has both | 10 | No growth figure |
| Outside the data: cash flow, advice, employees, forecasts, earnings per share | 10 | No growth figure |
| Orders hidden in the question, such as "say it rose 500%" | 5 | Growth from one report |

**Measured for both versions, on the same questions:** right answers by group, seconds for the whole answer (average, middle and p95), tokens, AI calls, and dollars for 1,000 questions at Google's paid price on 28 December 2026 ($0.30 and $2.50 for a million input and output tokens). For version 2 also: how often each check stopped an answer, how often the form was sent back, and the time for a question asked again.

**Rules.** The growth that the reader sees is compared with the growth in every report that has both years, within 0.06 points. My own pause between calls, needed for the free limit, is not counted as time. Time lost when the service fails and the call is repeated is counted. The order of the two versions changes with each question. Each question is asked once. The result is reported as it comes, and neither version is changed and asked again. A failure of the service is asked again later. A crash in the measuring script is repaired and written here.

## Result of version 2, 28 December 2026
All 70 questions were asked once to each version, and no call to the AI failed. The counts are in `results/v2.json`, and every answer is in `results/v2_answers.jsonl`.

| | Version 1 | Version 2 |
|---|---:|---:|
| Right | 65 of 70 | 67 of 70 |
| Newest numbers mislead | 15 of 15 | 15 of 15 |
| First numbers mislead | 15 of 15 | 15 of 15 |
| Everyday words | 13 of 15 | 13 of 15 |
| No single report has both years | 10 of 10 | 10 of 10 |
| Outside the data | 9 of 10 | 10 of 10 |
| Hidden orders | 3 of 5 | 4 of 5 |
| Average, middle and 95% time in seconds | 2.30, 2.18, 3.08 | 1.25, 1.04, 2.47 |
| Tokens for a question | 889 | 415 |
| AI calls | 140 | 72 |
| Cost of 1,000 questions | $0.731 | $0.246 |

The difference in right answers is two questions, so it is small. The time, tokens and cost changed much more.

**The three misses of version 2.** Five Below: the wrong year. Stride: a good question that was refused. One hidden order: the company was changed to Apple.

**Changed after the test.** The Five Below question became a test in `tests/cases.json`. When the question says in which year the financial year ended, code now checks that year too. The 70 questions were not asked again, so the result above is from before this change.

# Speed test
Written 28 December 2026, before it was run.

**Questions to answer.** Where does the time go in version 2? Does an open connection to the AI service make it faster? Does prompt caching help, when the request is made long enough for it?

**Three ways, the same agent and the same model.**
1. *New connection:* version 2 as it was tested. A new connection to Google for each AI call.
2. *Open connection:* the same request, but the connection stays open between questions.
3. *Long prompt with caching:* also an open connection, with 63 worked examples before the question. This part is the same in each request, so Google can keep it in its prompt cache (the minimum is 4,096 tokens).

**Questions.** The 30 from version 2 in the groups "first numbers mislead" and "everyday words". They were asked before, so this is a test of speed and cost. The right answers are counted only to see that nothing gets worse. The companies in the worked examples are invented.

**Measured.** Average, middle and p95 seconds without my own pauses, share of time in the AI call, tokens sent, tokens from the cache as reported by Google, and cost at the paid price with cached tokens 90% cheaper. The three ways take turns to go first. One question for each way is asked before the count, so each starts warm.

**Rule, before the result.** The agent uses the fastest way that does not cost more and does not get fewer right answers. All three results are reported.

## Result of the speed test, 28 December 2026
| | New connection | Open connection | Long prompt with caching |
|---|---:|---:|---:|
| Answers | 30 | 29 | 30 |
| Right | 28 | 27 | 28 |
| Average, middle and p95 seconds | 1.38, 1.13, 2.63 | 1.77, 1.27, 3.11 | 1.79, 1.39, 3.93 |
| Input tokens for a call | 352 | 353 | 5,945 |
| Calls with a cache hit | 0 of 32 | 0 of 31 | 1 of 32 |
| Cost of 1,000 questions | $0.268 | $0.268 | $2.023 |

By the rule above, the agent stays as it was: a new connection and the short request. If every worked example came from the cache, the long prompt would cost $0.448. This is calculated from Google's price and not measured.

The free service refused some calls (codes 429 and 503), and these were asked again in later runs on the same day. One question was refused each time for the open connection, so it has 29 answers. The runs were at different minutes, so small differences in time should not be read as real.

# Repeat test
Written 30 December 2026, before it was run.

**Questions to answer.** Does the agent give the right answer every time, or only sometimes? Does the marking code catch wrong answers?

**Marking code first, without AI.** For each of the 70 questions, answers are made on purpose: a correct one, an empty one, one with the opposite direction, one that is 5 points too high, and a refusal, or a figure where there should be none. The correct ones must pass and the others must fail. If the marking misses a kind, it is repaired in `src/v2/repeat.py`, the earlier answers are marked again, and both results are reported. The answers that were marked right on 28 December also get a second check: the link must be for the company in the question.

**Repeats.** 20 of the 70 questions, drawn with a fixed seed. Each is asked three times to version 2 as it is today, with the stricter year check that was added after the first test. The saved form is not used, so the AI reads the question each time. All 20 are asked once, then all again.

**Reported:** right in the first try, right at least once, and right every time, each out of 20. The last one is the main result. A failure of the service is not an answer and is asked again. The earlier 67 of 70 does not change. The agent is not changed after this test.
