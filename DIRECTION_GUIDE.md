# Labelling guide: does the sentence state a direction as a fact?

Written before the sentences were seen. Two AI labellers use it separately, and a third one decides where they differ. Each item is one sentence written for a reader about a company's revenue, operating income or net income. Give one label:

- `up`: a reader would take from the sentence, as a fact, that the figure rose. "Net income rose in 2021, but the reports differ" is `up`.
- `down`: a reader would take from it, as a fact, that the figure fell. "Revenue was $5 million in 2020 and $4 million in 2021" does not say it in words, so it is `none`.
- `none`: no direction is stated in words, or the direction is stated only as something that cannot be known or trusted. "It is not clear if revenue rose" and "The apparent fall cannot be relied on" are `none`.

Judge only the words. Do not check the company or the numbers.
