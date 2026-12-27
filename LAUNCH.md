# Launch document: safe growth answers in a research assistant

A proposal for a team whose AI assistant answers questions from company filings. The measured numbers are in [EVIDENCE.md](EVIDENCE.md). The stages and limits are proposals.

## The problem
An analyst asks how much a company grew. The assistant takes each year's number from a different annual report. If the company sold a business in between, growth can turn into a fall, and the answer still looks well sourced because both numbers are real.

With the newest number for each year, the direction is wrong in 1,436 of 149,139 yearly comparisons, about 1%. For the latest year it is rare, 2 of 8,148 for 2025. In a ten-year revenue history, 288 of 2,129 companies have at least one wrong direction. So the risk is in trend charts, older years and back-tests.

## The decision
**The data tool returns both years from one annual report. A warning is used only when no such report exists.**

In the test, a warning beside the wrong numbers did not stop the model: it answered all 116 times. When the tool gave both years from one report, none of the 110 misleading questions had a wrong direction. That second result is expected, because the matching numbers are handed over.

## What the user sees

| Case | Answer |
|---|---|
| One report has both years | Growth, both numbers, and a link to that report |
| Another report has a different number | The same, plus a line with the other number and its report |
| No single report has both years | Both numbers and their reports. No growth figure and no "up" or "down" |
| Company or year not found | "Not in the data", with nothing guessed |

The third row is stricter than the version tested here. In 15 questions about years three years apart, the model answered every time. So code holds back the growth figure in this case (`src/ask.py`). It was added after the test and needs its own test before launch.

## Stages

| Stage | What happens | Move on when |
|---|---|---|
| 1. Compare quietly | The new tool runs beside the old one. Users see the old answer. Every difference in direction is saved | 100 differences are read by an analyst, and the one-report answer is right in at least 95 |
| 2. Some users | One team gets the new answers, with the link to the report | 200 risky answers are read and none has a wrong direction, and at most 5% of questions about neighbouring years end without a figure |
| 3. Everyone | All growth questions use the new tool | The limits below hold |

## The number that switches it off
A random sample would miss the problem, because only about 1% of ordinary questions are affected. So the check looks only at **risky answers**: those where the newest numbers and the one-report numbers point in different directions. The old method is wrong in all of them.

Every week, 50 risky answers are compared with the report they link to. If 2 or more have the wrong direction, growth answers go back to showing the two numbers and their reports, without a growth figure. If 10% of risky answers were wrong, one weekly check would catch it 97% of the time. At 5%, it would catch it 72% of the time.

## What to watch

| Measure | Now | Why |
|---|---|---|
| Growth answers with a wrong direction | 0 of 110 misleading questions, one model | The reason for the change |
| Questions that end without a growth figure | Not measured on real questions | Too many, and people stop using it. Neighbouring years and longer periods are counted separately |
| Share of year pairs that one report covers | 99% one year apart, 67% two, 2% three | Shows where the tool cannot help |
| Time for the answer step | About 1.2 seconds, middle value | The one-report tool was as fast as the other two |

## Open questions
- The first launch covers neighbouring years. A trend chart can show each year's growth, each from its own report. One growth figure over three or more years needs those steps joined, and this is not built.
- One report does not remove the effect of a business that was bought. After a large purchase, the answer should say so. This is not built.
- Quarterly reports and non-US companies are outside the data.
- An analyst may want the older number on purpose, for example to see the whole company before a sale. The other number should stay one click away.
