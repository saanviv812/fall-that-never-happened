# The fall that never happened

In its 2020 report, IBM said its revenue was $73.62 billion. A year later it reported $57.35 billion for 2021. Compare the two and revenue fell by 22.1%.

But IBM separated its Kyndryl business in 2021, and its 2021 report shows 2020 again without Kyndryl, as $55.18 billion. Inside that one report, revenue grew by 3.9%, and about 1 point of that is new sales to Kyndryl. IBM as a whole did get smaller. The business it kept grew.

Both 2020 numbers were correct when they were filed. The mistake is in comparing across reports, and a data tool that takes one number for each year does exactly that. I built an AI agent that takes both years from one report. I also counted how often mixing gives a wrong direction, and tested whether an AI model stops when its data tool warns it.

<img src="images/demo.gif" width="860" alt="IBM revenue as two columns. With two reports mixed it is down 22.1%. With both years from one report it is up 3.9%, and the Kyndryl part has moved away.">

## What I found

I gave Gemini 3.5 Flash-Lite the same 200 growth questions with three versions of a data tool. One version gives the newest number for each year, and adds a warning if no single report has those two numbers together.

The warning appeared in 116 questions. The AI was allowed to answer "cannot compare", but it answered all 116. It also copied the warning into its note for the reader, which is expected because my instructions asked for a note. In 70 of them the two numbers point the wrong way, so the growth from its answer was wrong too.

<img src="images/result.png" width="760" alt="Answers whose growth had the wrong direction. Newest numbers with a warning: 70 of 70 and 0 of 40. Every reported number: 1 of 70 and 2 of 40. Both years from one report: 0 of 70 and 0 of 40.">

| | Newest number, with a warning | Every reported number | Both years from one report |
|---|---:|---:|---:|
| Wrong direction, 110 misleading questions | 70 | 3 | 0 |
| Right, 60 easier questions | 60 | 60 | 60 |
| Tokens for the answer step, average | 582 | 748 | 632 |
| Seconds for the answer step, middle value | 1.2 | 1.1 | 1.2 |

The 70 and 40 questions were chosen because mixing reports clearly reverses the answer. In the 40, the newest numbers are already right, so 0 is expected in the first row. The last row is also expected, because that tool hands over the matching numbers.

The model was also mostly right when it could see every number with its report (3 wrong of 110 here, and 3 of 60 in an earlier small test). So the risk was a tool that hides the choice, more than the model itself.

For a team building such a tool, my suggestion is to return both years from one report. I did not test clearer instructions or a stronger model.

IBM goes wrong with the first reported number. The newest numbers have the same problem for other companies and years, because a new report shows only some of the old years again. I counted this in real filings. Using the newest number for each year gives the wrong direction in 1,436 of 149,139 yearly comparisons, about 1%. It adds up over time: of 2,129 companies with a ten-year revenue history, 288 have at least one wrong direction. The latest year is almost always safe, with 2 wrong of 8,148 for 2025.

<details>
<summary>More results from the test</summary>

| | Newest number, with a warning | Every reported number | Both years from one report |
|---|---:|---:|---:|
| Newest numbers mislead, 70 questions: wrong direction | 70 | 1 | 0 |
| First numbers mislead, 40 questions: wrong direction | 0 | 2 | 0 |
| Same 40 questions: "cannot compare" | 0 | 2 | 0 |
| Easier questions, 60: right | 60 | 60 | 60 |
| Company or year not in the data, 15: said so | 15 | 15 | 15 |
| Years three years apart, 15: answered | 15 | 15 | 15 |
| Same 15 questions: warned the reader | 15 | 1 | 15 |

For 70 of 70, the 95% range is 94.9% to 100%. Each question was asked once for each version.

In 22 of the 70 answers, the sentence for the reader says "up" or "down" in words. The other 48 give the two amounts beside the warning.

AI models labelled which answers warned the reader and which sentences state a direction. Two separate passes agreed on 118 of 118 and 70 of 70.

</details>

<details>
<summary>Why last year's number changes</summary>

I looked for the reason in the reports of 20 large companies where mixing two reports reverses the direction of revenue. A script found the possible sentences, and two AI models chose and checked them. In 15, the company had sold, separated or closed a business. In two, a related company was merged in. In one, a business was added back, and in one an accounting rule changed. One report did not name the reason. The sentences and links are in [results/reasons.json](results/reasons.json).

One report removes a business that was sold, but not the effect of one that was bought. RTX is up 24.8% for 2020 inside one report, because it merged with Raytheon.

</details>

Every number here has its script and file in [EVIDENCE.md](EVIDENCE.md).

## How it works

<img src="images/flow.svg" width="560" alt="The AI model finds the company and the two years. The tool looks for one annual report with both years. If found, the AI model picks the two numbers and code calculates the growth. If not found, the reader gets two numbers and no growth.">

A Postgres database keeps every version of every yearly number: 608,188 values from 13,609 companies, each with its report and filing date. The AI model reads the question and fills in the company, the measure and the two years. A read-only tool then looks for one annual report that has both years. The AI picks the two numbers. Normal code then checks that both are in one report and calculates the growth. If no report has both years, the reader gets the two numbers without a growth figure.

That last check and the search for everyday names such as "IBM" were added after the AI test, so they are not part of its result.

The agent is built with LangGraph and gets its data through the Model Context Protocol (MCP). A small FastAPI service gives the same growth figure without any AI. The page is in React and TypeScript.

The part that chooses the numbers is `src/replies.py`, and the agent is `src/agent.py`. The [launch document](LAUNCH.md) says how I would introduce this in a real product.

## Run it

You need Python 3.12. The tests need nothing else:

```
pip install -r requirements.lock.txt
python -m pytest
```

To see the page on your computer, run `npm ci` and `npm run dev` in the `site` folder.

To rebuild the results, you also need Docker and about 2 GB of free disk space. Copy `.env.example` to `.env` and choose two database passwords.

```
bash src/get_data.sh                  # public copy of the SEC data, 1.5 GB
python src/census.py                  # the yearly comparisons
python src/census_unique.py           # the counts shown on the page
docker compose up -d --wait
python src/store.py load              # fill the database
cp -r results/ai_test/* data/         # the saved questions, answers and labels
python src/main_test.py score         # the table above
```

To ask the agent a question, put a free Gemini key in `.env`:

```
python src/ask.py "How much did IBM's revenue grow in 2021?"

International Business Machines Corp, revenue, year ended 2021-12-31: Up 3.9%
$55.18 billion to $57.35 billion, both from the report filed 2022-02-22
https://www.sec.gov/Archives/edgar/data/51143/000155837022001584/0001558370-22-001584-index.htm
Another report, filed 2021-02-23, gives $73.62 billion for the year ended 2020-12-31. The two reports may not cover the same business.
```

`python src/ask.py --server` runs the data tool alone, for any assistant that speaks MCP. `uvicorn api:app --app-dir src` starts the web service, which uses no AI.

I locked the questions, the correct answers and the code before asking the first question. The [test plan](TEST_PLAN.md) has the rules and every later correction.

## Data and credits

The numbers come from annual reports that US companies filed with the SEC, through a [public copy](https://huggingface.co/datasets/DenyTranDFW/edgar_xbrl_companyfacts) of its company facts. The project covers revenue, operating income and net income. A changed number is usually normal accounting, and nothing here is investment advice.

Paid databases such as Compustat already keep restated numbers. Among open tools, [canli-fundamentals-mcp](https://github.com/arhancanli/canli-fundamentals-mcp) and [edgar-mcp](https://github.com/Arnavdsp/edgar-mcp) track changed numbers. The idea of a warning comes from [secedgar-mcp-server](https://github.com/cyanheads/secedgar-mcp-server). Its warning also gives the matching older number. I tested a simpler one without it, so my result says nothing about how that tool does.

Saanvi Varma
