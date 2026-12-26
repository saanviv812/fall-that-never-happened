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

## Part C, first draft of the main test
The basis check picks two numbers from one report, and the fair answer is defined the same way. So "the check gives the fair answer" is true by definition and is never reported as a finding. The main test measures what can still go wrong from a plain question: company, year, measure, choice of tool, refusal, and whether the final sentence agrees with the calculated number. A simple function without any AI is one of the versions compared. The full plan is written and reviewed before the agent is built.
