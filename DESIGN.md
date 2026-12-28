# Design

**Question the screen answers:** how can a company's revenue fall in one answer and grow in another?
**Reader:** someone who gives the page five seconds first, and one minute if it is clear.

## Directions tried
**A. Two columns.** A tall column for last year, a shorter one for this year, and the extra part marked in yellow. It was built first. The reader saw two big blocks and had to work out what the yellow part meant. The main fact, that one year is printed with two amounts, was only in a caption.

**B. Two reports side by side.** The two annual reports as sheets of paper, with the same year on the same line. The reader sees 2020 twice with two amounts. A highlighter shows which numbers each answer uses, and both answers are always on the screen.

**Choice: B.** There are three numbers in the example. A few exact numbers are easier to read as numbers than as shapes, and changed figures are usually compared by putting the same year on one line across the releases. It also shows the thing itself, a company's report.

## Rules for this page
- First screen: one heading, two reports, two answers.
- The highlighter marks the numbers that an answer uses, and nothing else.
- Wrong and right have a word and a sign, never colour alone.
- Every amount is on the report it came from, with a link to it.
- Shares are drawn as 100 small reports, because "14 in 100" is easier than 13.5%.
- The company search uses the same drawing as the first screen.

## References read
- **Apple:** full-width bands where the change of colour is the divider, one object for each screen, one colour for everything that can be clicked, short lines and few words.
- **Stripe:** deep navy behind white working objects, and figures of equal width.
- **NerdWallet:** numbers in line with each other, separated by thin lines.

None of their logos, colours, fonts or layouts are used.

## Tokens
All of them are in `site/src/tokens.css`. Navy and white for the page, a yellow highlighter, gold for wrong results in a drawing, one blue for links.
- **Type:** Source Serif only for what is printed in a report, Urbanist for headings and answers, Figtree for the other text.
- **Shadows:** only the edge of the pages under a report.
- **Motion:** the highlighter moves when an answer is chosen. With reduced motion it changes at once.

## States
Loading, a file that cannot be loaded, no company found, a company with nothing to show, a case with three reports, a negative number, long names, and a 320 px phone.
