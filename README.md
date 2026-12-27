# The fall that never happened

In its 2020 report, IBM said its revenue was $73.62 billion. A year later it reported $57.35 billion for 2021. Compare the two and revenue fell by 22.1%.

But IBM separated its Kyndryl business in 2021, and its 2021 report shows 2020 again without Kyndryl, as $55.18 billion. Inside that one report, revenue grew by 3.9%. IBM as a whole did get smaller. The business it kept grew.

Both 2020 numbers were correct when they were filed. The mistake is in comparing across reports, and an AI agent that reads company filings can easily do that. I counted how often this gives a wrong direction, then tested whether an AI model stops when its data tool warns it.

<img src="images/demo.gif" width="860" alt="IBM revenue as two columns. With two reports mixed it is down 22.1%. With both years from one report it is up 3.9%, and the Kyndryl part has moved away.">

## What I found

I gave Gemini 3.5 Flash-Lite the same 200 growth questions with three versions of a data tool. One version gives the newest number for each year, and adds a warning if the two numbers may not be comparable.

The warning appeared in 116 questions. The AI was allowed to answer "cannot compare", but it answered all 116 and copied the warning into its note for the reader. In 70 of them the two numbers point the wrong way, so the growth from its answer was wrong too.

<img src="images/result.png" width="760" alt="Answers whose growth had the wrong direction. Newest numbers with a warning: 70 of 70 and 0 of 40. Every reported number: 1 of 70 and 2 of 40. Both years from one report: 0 of 70 and 0 of 40.">

The 70 and 40 questions were chosen because mixing reports clearly reverses the answer. In the 40, the newest numbers are already right, so 0 is expected in the first row. The last row is also expected, because that tool hands over the matching numbers.

For a team building such a tool, my suggestion is to return both years from one report. I did not test clearer instructions, a stronger model, or code that stops the answer.

I also counted how often the problem comes up in real filings. Using the newest number for each year gives the wrong direction in 1,519 of 149,359 yearly comparisons, about 1%. It adds up over time: of 2,139 companies with a ten-year revenue history, 293 have at least one wrong direction. The latest year is almost always safe, with 2 wrong of 8,153 for 2025.

<details>
<summary>More numbers from the test</summary>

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

I read the reports of 20 large companies where mixing two reports reverses the direction of revenue. In 15, the company had sold, separated or closed a business. In two, a related company was merged in. In one, a business was added back, and in one an accounting rule changed. One report did not give a reason. The sentences and links are in [results/reasons.json](results/reasons.json).

</details>

Every number here has its script and file in [EVIDENCE.md](EVIDENCE.md).

## How it works

<img src="images/flow.svg" width="560" alt="The AI model finds the company and the two years. The tool looks for one annual report with both years. If found, code calculates the growth and the AI writes the answer. If not found, the reply has the newest numbers and a warning.">

A Postgres database keeps every version of every yearly number: 608,188 values from 13,609 companies, each with its report and filing date. The AI model reads the question and fills in the company, the measure and the two years. A read-only tool then looks for one annual report that has both years. Normal code calculates the growth, and also checks that the AI used numbers the tool gave it.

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

`uvicorn api:app --app-dir src` starts the web service. Asking the AI again needs a free Gemini key.

I locked the questions, the correct answers and the code before asking the first question. The [test plan](TEST_PLAN.md) has the rules and every later correction.

## Data and credits

The numbers come from annual reports that US companies filed with the SEC, through a [public copy](https://huggingface.co/datasets/DenyTranDFW/edgar_xbrl_companyfacts) of its company facts. The project covers revenue, operating income and net income. A changed number is usually normal accounting, and nothing here is investment advice.

Paid databases such as Compustat already keep restated numbers. Among open tools, [canli-fundamentals-mcp](https://github.com/arhancanli/canli-fundamentals-mcp) and [edgar-mcp](https://github.com/Arnavdsp/edgar-mcp) track changed numbers. The idea of a warning comes from [secedgar-mcp-server](https://github.com/cyanheads/secedgar-mcp-server). Its warning also gives the matching older number. I tested a simpler one without it, so my result says nothing about how that tool does.

Saanvi Varma
