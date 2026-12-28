# Launch document: safe growth answers in a research assistant

A proposal for a team whose AI assistant answers questions from company filings. The measured numbers are in [EVIDENCE.md](EVIDENCE.md). The stages and limits are proposals.

## The problem
An analyst asks how much a company grew. The assistant takes each year's number from a different annual report. If the company sold a business in between, growth can turn into a fall, and the answer still looks well sourced because both numbers are real.

With the newest number for each year, the direction is wrong in 1,436 of 149,139 yearly comparisons, about 1%. For the latest year this is rare, 2 of 8,148 for 2025. With the first number reported for each year, as in the IBM example, it is 70 of 8,148 for 2025. In a ten-year revenue history, 288 of 2,129 companies have at least one wrong direction. So the risk is in trend charts, older years, back-tests, and any tool that keeps the first number.

## The decision
**The data tool returns both years from one annual report. A warning is used only when no such report exists.**

In the test, a warning beside the wrong numbers did not stop the model: it answered all 116 times. When the tool gave both years from one report, none of the misleading questions had a wrong direction (0 of 70 where the newest numbers mislead, 0 of 40 where the first numbers do). That second result is expected, because the matching numbers are handed over.

## What the user sees

| Case | Answer |
|---|---|
| One report has both years | Growth, both numbers, and a link to that report |
| Another report has a clearly different number | The same, plus a line with the other number and the date of its report |
| No single report has both years | Both numbers and their reports. No growth figure and no "up" or "down" |
| Two reports each have both years and disagree on the direction | Both answers, with a line that says they disagree. The count found 467 such cases |
| Company or year not found | "Not in the data", with nothing guessed |

The answer without a growth figure is stricter than the version in the main test. In 15 questions about years three years apart, the model answered every time. So code holds back the growth figure in this case (`src/v2/agent.py`). Version 2 was tested by itself on 70 other questions.

## Stages
Only about 1% of ordinary questions are affected, so waiting for them to come up would need about 5,000 questions to see 50. The count above already lists 1,436 cases where the newest numbers reverse the direction. A **fixed set** is used instead. It has both kinds: cases where the newest numbers mislead and cases where the first numbers do. For each case, an analyst writes down the right company, measure, years and direction before launch.

| Stage | What happens | Move on when |
|---|---|---|
| 1. Fixed set | The new tool answers 200 cases from the list. Users see nothing | At most 1 of 200 has a wrong direction |
| 2. One team | The team gets the new answers with the link to the report. An analyst reads 50 ordinary answers each week for the right company, measure and years | Four weeks with no wrong company, and at most 5% of questions about neighbouring years end without a figure |
| 3. Everyone | All growth questions use the new tool | The limit below holds |

## The number that switches it off
Every week, and after every change of model or tool, 50 cases, drawn fresh at random from the fixed set, are asked again. **If 3 or more have the wrong direction, growth answers go back to showing the two numbers and their reports, without a growth figure.**

If 10% of such answers were wrong, one weekly check would notice it 89% of the time. At 5%, it would notice 46% of the time, so a small problem can take a few weeks to show. If 2% were wrong, it would switch off in 7.8% of weeks, and at 1% in 1.4%.

## What to watch

| Measure | Now | Why |
|---|---|---|
| Growth answers with a wrong direction | 0 of 70 and 0 of 40 misleading questions, one model | The reason for the change |
| Questions that end without a growth figure | Not measured on real questions | Too many, and people stop using it. Neighbouring years and longer periods are counted separately |
| Share of year pairs that one report covers | 99% one year apart, 67% two, 2% three | Shows where the tool cannot help |
| Time for the answer step | About 1.2 seconds, middle value | The one-report tool was as fast as the other two |

## Open questions
- The first launch covers neighbouring years. A trend chart can show each year's growth, each from its own report. One growth figure over three or more years needs those steps joined, and this is not built.
- One report does not remove the effect of a business that was bought. After a large purchase, the answer should say so. This is not built.
- Quarterly reports and non-US companies are outside the data.
- An analyst may want the older number on purpose, for example to see the whole company before a sale. The other number should stay one click away.
