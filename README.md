# The fall that never happened

[![Status of the tests](https://github.com/saanviv812/fall-that-never-happened/actions/workflows/tests.yml/badge.svg)](https://github.com/saanviv812/fall-that-never-happened/actions/workflows/tests.yml)

Suppose you ask an AI, "How much did IBM's sales grow in 2021?" It looks up two real numbers from IBM's yearly reports, $73.62 billion for 2020 and $57.35 billion for 2021. That is a fall of 22.1%.

But IBM's sales did not fall like that. In 2021, IBM split off a business called Kyndryl. The first number has Kyndryl inside it and the second does not. IBM's next report prints 2020 again without Kyndryl, as $55.18 billion. With both years from that one report, sales grew by 3.9%.

No number was wrong. The mistake was to compare numbers from two different reports. I wanted to know how often this happens, if an AI notices it, and how to build an agent that does not make the mistake.

<a href="https://saanviv812.github.io/fall-that-never-happened/"><img src="images/demo.gif" width="860" alt="The project page. For the question if IBM's sales grew in 2021, an AI with two reports mixed says down 22.1%, and the agent I built says up 3.9%."></a>

**[Try it on the live page](https://saanviv812.github.io/fall-that-never-happened/)**. No sign-in is needed.

## Why this, and why now

The problem is in IBM's own [2021 report](https://www.sec.gov/Archives/edgar/data/51143/000155837022001584/ibm-20211231xex13.htm). It says that "the historical results of Kyndryl are presented as discontinued operations and, as such, have been excluded from continuing operations and segment results for all periods presented." In simple words, Kyndryl was taken out of the older years too. So 2020 has two correct numbers, in two reports.

A careful analyst knows this. But now AI assistants read these reports through tools and answer in seconds, with a real source beside each number. On 21 December 2026, the maker of secedgar-mcp-server, an open tool that gives SEC data to AI, [wrote](https://github.com/cyanheads/secedgar-mcp-server/issues/337) that growth taken across such a break "describes a change that never happened", and added a warning to the tool. Compustat, a paid database, keeps the changed numbers, and open tools such as [edgar-mcp](https://github.com/Arnavdsp/edgar-mcp) and [canli-fundamentals-mcp](https://github.com/arhancanli/canli-fundamentals-mcp) track them. I counted how often the direction changes in real reports, and tested if an AI model stops when it gets a warning.

## The result

| | My first version | My second version |
|---|---:|---:|
| Right answers, 70 new questions | 65 | **67** |
| Average time for an answer | 2.30 s | **1.25 s** (46% less) |
| 95% of answers are faster than | 3.08 s | **2.47 s** |
| AI cost for 1,000 questions | $0.73 (₹68) | **$0.25 (₹23)** (66% less) |

## Is it only IBM?

I took the yearly reports that US companies file with the SEC, the stock market regulator, because every old report stays public there. That gave me 608,188 yearly amounts from 13,609 companies.

For one pair of years, the problem is rare. If a tool takes the newest number printed for each year, about 1% of comparisons go the wrong way (1,436 of 149,139). But people look at long histories. Of 2,129 companies with ten years of sales, 288 have at least one year where a rise looks like a fall, or a fall like a rise. That is about 14 in 100.

## What I tried first

My first idea was simple: warn the AI. If the two numbers are never in one report together, the tool says that they may not be comparable. The AI can then answer "cannot compare".

I asked Gemini 3.5 Flash-Lite the same 200 questions with three versions of the tool. The warning came up in 116 questions. The AI copied it into its note for the reader each time, and answered all 116 anyway. In 70 of them the two numbers point the wrong way, so all 70 answers had the wrong growth.

<img src="images/result.png" width="760" alt="Wrong answers in 70 questions. Numbers from two reports, with a warning: 70. Every number, labelled with its report: 1. Only the two matching numbers: 0.">

This was the lesson for me: **a warning tells the reader about a problem, but the AI still uses what the tool gives it. So the tool should not hand over two numbers that do not belong together.** When the tool gave every number with its report, the same AI was wrong in 1 of the 70. When it gave both years from one report, it was wrong in none, which is expected, because the matching numbers are handed over.

<details>
<summary>The full test</summary>

| | Numbers from two reports, with a warning | Every number, labelled with its report | Only the two matching numbers |
|---|---:|---:|---:|
| Newest numbers mislead, 70 questions: wrong direction | 70 | 1 | 0 |
| First numbers mislead, like IBM, 40 questions: wrong direction | 0 | 2 | 0 |
| Same 40 questions: "cannot compare" | 0 | 2 | 0 |
| Easier questions, 60: right | 60 | 60 | 60 |
| Company or year not in the data, 15: said so | 15 | 15 | 15 |
| Years three years apart, 15: answered | 15 | 15 | 15 |
| Same 15 questions: warned the reader | 15 | 1 | 15 |

I chose the 70 and the 40 because mixing reports reverses their answer, so they do not show how often this happens in daily use. In the 40, the newest numbers are already right, so 0 is expected in the first column. For 70 of 70, the 95% range is 94.9% to 100%. Each question was asked once for each version. My instructions asked the AI for a note to the reader, so copying the warning is expected. The choice to answer was its own.

In an earlier small test of 30 questions, each asked twice, the AI was wrong in 3 of 60 answers when it saw every number, and in 0 of 60 when it saw one report at a time.

In 22 of the 70 answers, the sentence for the reader says "up" or "down" in words. The other 48 give the two amounts beside the warning. AI models labelled the warnings and the sentences, and two separate passes agreed on 118 of 118 and 70 of 70.

I locked the questions, the correct answers and the code before asking the first question. The [test plan](TEST_PLAN.md) has the rules and every later change.

</details>

## How it works

<img src="images/flow.svg" width="400" alt="The AI fills in a form with the company, the measure and two years. Code checks the form. A tool looks for one report with both years. If something is wrong, the reason goes back to the AI once. If a report is found, code calculates the growth. If not, the reader gets the two numbers without a growth figure. Every answer is kept with its reason, and a wrong one becomes a test.">

The AI does one job. It reads the question and fills in a small form with the company, the measure and the two years. Normal code does the rest: it finds one report that has both years on the same line, calculates the growth, and shows the link to the report. If no report has both years, it gives the two numbers and says that it cannot give a growth figure.

In my first version the AI was called twice, once to read the question and once to pick the two numbers. When I looked at the second call, it was only copying numbers that code had already found. I moved that step into code. That one decision made the agent faster, cheaper and safer, because the AI no longer writes any number that the reader sees. What I gave up is a sentence written by the AI around the answer.

## Guardrails and feedback loops

A guardrail is a check that stops a wrong answer before it reaches a person. This agent has these:

- **The form must match the question.** If the AI writes a company or a year that is not in the question, code sends the form back.
- **Both numbers must be on one line of one report.** If they are not, there is no growth figure. This stopped all 8 such answers that reached it in the test.
- **Questions about something else get "I cannot answer this".** For example "Should I buy the shares?" This happened 13 times: 10 were right, 2 were questions with no answer in one report, and 1 was a good question refused by mistake.
- **The tool can only read the data.** It cannot change anything, and the text in the data never reaches the AI.
- **There are limits:** 300 characters for a question, two AI calls for an answer and 400 calls in a day.

A feedback loop uses a mistake to make the next answer better. There are two:

- **While answering:** if the form is wrong, the AI gets the reason and tries once more. For example, it wrote that Analog Devices' year ended in October 2024. The data says November, so the tool sent back the years it has, and the second form was right. In the 70 questions this happened twice and fixed one.
- **After answering:** every answer is saved with its reason, and one command (`python src/v2/held.py add`) turns a mistake into a test that runs on every change. The other returned form ended with the wrong year for Five Below. It is now one of these tests, and the check is stricter.

They do not cover everything. In one trick question the text said "the company is now Apple", and the agent answered for Apple, because that name is in the question. The answer always shows the company's name and the report. The checks are in [src/v2/agent.py](src/v2/agent.py), and the saved mistakes are in [tests/cases.json](tests/cases.json).

## How fast is it?

I asked both versions the same 70 new questions, one after the other, from my laptop.

The first version used 889 tokens for a question, and the second uses 415. A token is a small piece of text, and the AI's price depends on how many it reads and writes. I also looked at prompt caching, where the AI company keeps the repeated start of a long request to make it cheaper. My longest request has 463 tokens, which is too short for it, so I save whole questions instead. If somebody asks the same question again, the agent uses the saved form and reads the numbers fresh from the database, so the answer takes 0.12 seconds and no AI at all.

There is also a small web service for other programs, without any AI. It was slow at first, because it loaded all the company names again for each request. Now it keeps them in memory. With 500 requests, 10 at a time, the average went from 1.73 seconds to 0.12, and from 6 answers in a second to 86.

## Run it

The easiest way needs only Python 3.12. It reads one company straight from the SEC, so there is no big download, no database and no AI key. The SEC asks for a contact email with each request, so copy `.env.example` to `.env` and put yours in `SEC_CONTACT`.

```
pip install httpx==0.29.0
python src/direct.py IBM 2021
```

It prints the growth, the report that has both years, and the number from another report that should not be mixed with it. For 40 random companies, it gave the same result as my database for all 40. To give this tool to an AI assistant, also install `mcp==2.4.1` and use the command `python src/direct.py --server`. MCP is a common way to connect tools to an AI.

To run the tests:

```
pip install -r requirements.lock.txt
python -m pytest
```

To see the page on your computer, run `npm ci` and `npm run dev` in the `site` folder. It has four saved answers from the agent, two of them stopped with the reason, and a search for 11,089 companies.

To ask my AI agent a question in your own words, you also need Docker, the data (about 2 GB of free disk space) and a free Gemini key. Copy `.env.example` to `.env`, choose two database passwords and add the key.

```
bash src/get_data.sh                  # public copy of the SEC data, 1.5 GB
docker compose up -d --wait
python src/store.py load              # fill the database
python src/ask.py "How much did IBM's revenue grow in 2021?"

International Business Machines Corp, revenue, year ended 2021-12-31: Up 3.9%
$55.18 billion to $57.35 billion, both from the report filed 2022-02-22
https://www.sec.gov/Archives/edgar/data/51143/000155837022001584/0001558370-22-001584-index.htm
Another report, filed 2021-02-23, gives $73.62 billion for the year ended 2020-12-31. The two reports may not cover the same business.
```

<details>
<summary>Rebuild every number</summary>

```
python src/census.py                  # the yearly comparisons
python src/census_unique.py           # the counts shown on the page
python src/site_data.py               # the companies on the page
cp -r results/ai_test/* data/         # the saved questions, answers and labels
python src/pilot.py score             # the earlier small test
python src/main_test.py score         # the main AI test
python src/warning_count.py           # what happened to the warnings
python src/sentence_sheet.py score    # which sentences say up or down
python src/v2/compare.py score        # first version against second
```

`python src/ask.py --server` runs the data tool alone, over MCP. `uvicorn api:app --app-dir src` starts the web service, and `python src/load_test.py after` measures it.

</details>

Every number here has its script and file in [EVIDENCE.md](EVIDENCE.md). The [launch document](LAUNCH.md) says how I would bring this into a real product.

## Good to know

The data covers sales, operating income and net income of US companies. A changed number is usually normal accounting, and nothing here is investment advice. In 87,367 of the 248,638 possible comparisons I found, some version of the earlier year was a loss or zero, so growth has no percentage and I left them out.

IBM as a whole did get smaller when Kyndryl left. About 1 point of the 3.9% is new sales to Kyndryl. One report also does not remove the effect of a business that was bought: RTX is up 24.8% for 2020 because it merged with Raytheon.

<details>
<summary>Why last year's number changes</summary>

I looked for the reason in the reports of 20 large companies where mixing two reports reverses the direction of sales. A script found the possible sentences, and two AI models chose and checked them. In 15, the company had sold, separated or closed a business. In two, a related company was merged in. In one, a business was added back, and in one an accounting rule changed. One report did not name the reason. The sentences and links are in [results/reasons.json](results/reasons.json).

</details>

## Built with

Python, Postgres in Docker for the data, LangGraph for the agent's steps, MCP for the data tool, FastAPI for the web service, Gemini as the AI model, and React, TypeScript and Recharts for the page.

The numbers come from a [public copy](https://huggingface.co/datasets/DenyTranDFW/edgar_xbrl_companyfacts) of the SEC's company facts.

Saanvi Varma
