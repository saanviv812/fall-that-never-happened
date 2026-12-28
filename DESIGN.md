# Design

**The question the page answers:** why does an AI say that a company's sales fell when they grew?
**Reader:** someone who has never heard of this problem and gives the page a few seconds first.

## Three directions
**A. Two columns.** A tall column for last year and a short one for this year, with the extra part in yellow. The reader saw two blocks and had to guess what the yellow part meant.

**B. Two reports side by side on a dark page.** It showed that 2020 is printed twice with two amounts. But it opened with the numbers, before the reader knew what the question was.

**C. One question and two answers on a light page.** It opens with a question that a person could ask, "Did IBM's sales grow in 2021?", and shows one wrong and one right answer. The rest of the page follows what a new reader asks next.

**Choice: C.** I showed only screenshots to two AI readers who knew nothing about the project. Both could explain the problem and its reason after one read. They also found places where the page seemed to disagree with itself, and those were changed.

## Order of the page
1. What goes wrong? One question, two answers.
2. Why was the first answer wrong? Bars that show the business that left.
3. What is the right way? The two reports, with the numbers to use marked.
4. Is it only IBM? 14 of 100 squares.
5. Can we simply warn the AI? Three bars.
6. How does my agent work? Three steps, then saved answers to open.
7. What stops a wrong answer? How often each check acted, and how a mistake is used.
8. What was slow and costly? Before and after, then the prompt caching test.
9. Try another company.
10. Where can this be used? One command for a reader's own numbers.

## Why each picture
| Data | Picture | Reason |
|---|---|---|
| A total with a part that left | Stacked bars, IBM on the left | The kept part starts at the same line in both years. The reader takes the other part out with one button, and the answer changes from down 22.1% to up 3.9% |
| Exact printed numbers | Two reports as paper | The point is where each number is printed |
| 14 in 100 | 100 squares | A share is easier to see as a count |
| 70, 1 and 0 wrong of 70 | Bars on a full track | The track shows all 70 questions |
| Three costs for the same questions | Bars from zero with one scale | The shortest bar is the choice that was made |
| Two years, wrong and right | Two small bar charts with one scale | The heights can be compared between the two |

Recharts draws the bars.

## Rules for this page
- A word is explained before it is used, or left out.
- Dark text on light backgrounds.
- Wrong and right always have a word and a sign, never colour alone.
- One blue for everything that can be clicked.
- Details wait behind one line.

## Reference
Sizes, spacing, round buttons and full-width bands follow a public description of Apple's website. The colours, fonts, pictures and words are this project's own, and no logo or image of Apple is used.

## Tokens
All of them are in `site/src/tokens.css`. White and light grey bands, navy text, navy for the business that IBM kept, gold for the one that left, red for wrong, green for right. Inter for the page, Source Serif only for text printed in a report and for the exact warning.

## States
Loading, a file that cannot be loaded, no company found, a company with nothing to show, a negative number, long names, and a 320 px phone.
