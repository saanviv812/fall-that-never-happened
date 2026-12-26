# Design

**Question the screen answers:** did this number really fall, or were two different reports compared?
**Reader:** someone who gives the page five seconds first, and one minute if it is clear.

## Directions tried
**A. The column that breaks.** Two columns, last year and this year. The older report's column is taller. The part that the newer report leaves out breaks away from the top, and the line between the columns turns from down to up.

**B. Two open reports.** Two printed pages side by side, with last year's line marked on both. It is faithful to the source, but the reader has to find and compare four numbers before the idea is clear. It is also close to the paper look of project 1.

**Choice: A.** The slope shows the wrong answer and the correct one without any reading. The same drawing works for every company in the search.

## Rules for this page
- First screen: one heading, one drawing, one switch, one growth figure.
- Marigold has one meaning everywhere: the numbers do not come from the same report, so the comparison is wrong.
- Every column has its value and the report it came from.
- The search uses the same drawing as the first screen.

## Principles taken from the references
NerdWallet: numbers in line with each other, separated by thin lines, almost no shadows. Wise: one working money object beside the main message. Stripe: figures of equal width wherever amounts are compared. None of their colours, fonts or layouts are used.

## Tokens
All of them are in `site/src/tokens.css`. White page, near-black columns, one marigold. Text contrast is at least 4.5:1, and marigold is never used for text on white.
- **Type:** Urbanist for headings and amounts, Figtree for text.
- **Corners:** square, because the columns are square. **Shadows:** none.
- **Motion:** when the switch changes, the part lifts off and the line turns. With reduced motion, the final state shows at once.

## States
Loading, a file that cannot be loaded, no company found, a company with no reversed comparison, a negative number, long names, and a 360 px phone.
