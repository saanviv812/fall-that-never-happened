# The fall that never happened

[![Status of the tests](https://github.com/saanviv812/fall-that-never-happened/actions/workflows/tests.yml/badge.svg)](https://github.com/saanviv812/fall-that-never-happened/actions/workflows/tests.yml)

Suppose you ask an AI, "How much did IBM's sales grow in 2021?" It looks up two real numbers from IBM's yearly reports, $73.62 billion for 2020 and $57.35 billion for 2021. That is a fall of 22.1%.

But IBM's sales did not fall like that. In 2021, IBM split off a business called Kyndryl. The first number has Kyndryl inside it and the second does not. IBM's next report prints 2020 again without Kyndryl, as $55.18 billion. With both years from that one report, sales grew by 3.9%.

No number was wrong. The mistake was to compare numbers from two different reports. This is the story of how I found out how often it happens, tried to stop an AI from doing it, failed, and then built an agent that does not.

<a href="https://saanviv812.github.io/fall-that-never-happened/"><img src="images/demo.gif" width="860" alt="The project page. For the question if IBM's sales grew in 2021, an AI with two reports mixed says down 22.1%, and the agent I built says up 3.9%."></a>

**[Try it on the live page](https://saanviv812.github.io/fall-that-never-happened/)**. No sign-in is needed.

```mermaid
flowchart TD
  A["One question about IBM gets a wrong answer"] --> B["Is it only IBM?<br/>No. 288 of 2,129 companies"]
  B --> C["I warn the AI<br/>70 of 70 answers still wrong"]
  C --> D["I give it only the matching numbers<br/>0 of 70 wrong"]
  D --> E["I build an agent on this idea<br/>65 of 70 right, $0.73 for 1,000 questions"]
  E --> F["I move one step from the AI to code<br/>67 of 70 right, $0.25"]
  F --> G["I try prompt caching<br/>It costs more, so I leave it out"]
  classDef bad fill:#fdeeed,stroke:#c8372d,color:#14213d
  classDef good fill:#e9f6f1,stroke:#0f7f5a,color:#14213d
  classDef plain fill:#f4f6fa,stroke:#24406e,color:#14213d
  class A,C,G bad
  class D,F good
  class B,E plain
```

## Why this, and why now

The problem is in IBM's own [2021 report](https://www.sec.gov/Archives/edgar/data/51143/000155837022001584/ibm-20211231xex13.htm). It says that "the historical results of Kyndryl are presented as discontinued operations and, as such, have been excluded from continuing operations and segment results for all periods presented." In simple words, Kyndryl was taken out of the older years too. So 2020 has two correct numbers, in two reports.

A careful analyst knows this. But now AI assistants read these reports through tools and answer in seconds, with a real source beside each number. On 21 December 2026, the maker of secedgar-mcp-server, an open tool that gives SEC data to AI, [wrote](https://github.com/cyanheads/secedgar-mcp-server/issues/337) that growth taken across such a break "describes a change that never happened", and added a warning to the tool. Compustat, a paid database, keeps the changed numbers, and open tools such as [edgar-mcp](https://github.com/Arnavdsp/edgar-mcp) and [canli-fundamentals-mcp](https://github.com/arhancanli/canli-fundamentals-mcp) track them. But I could not find how often the direction really changes, or if an AI stops when it gets a warning. So I started there.

## First, I checked if it was only IBM

US companies file their yearly reports with the SEC, the stock market regulator, and every old report stays public. I took 608,188 yearly amounts from 13,609 companies and compared each year with the one before it.

For one pair of years, the problem is rare. If a tool takes the newest number printed for each year, about 1% of comparisons go the wrong way (1,436 of 149,139). But people look at long histories. Of 2,129 companies with ten years of sales, 288 have at least one year where a rise looks like a fall, or a fall like a rise. That is about 14 in 100, so it was worth fixing.

## So I warned the AI. It answered anyway

My first idea was the simple one. If two numbers are never in one report together, the tool tells the AI that they may not be comparable. The AI can then say "cannot compare".

I asked Gemini 3.5 Flash-Lite 200 questions. The warning came up in 116 of them. The AI copied it into its note for the reader each time, and then answered all 116. In 70 of these, the two numbers point the wrong way, so all 70 answers were wrong.

My idea had failed, but it showed me where to look. **A warning tells the reader about a problem, but the AI still uses what the tool gives it. So the tool should not hand over two numbers that do not belong together.**

## Then I changed what the AI gets

I asked the same questions again in two other ways. When every number came with the name of its report, the AI was wrong in 1 of the 70. When it got only the two numbers from one report, it was wrong in none. That is expected, because the matching numbers are handed over, and it is why I built on it.

<img src="images/result.png" width="760" alt="Wrong answers in 70 questions. Numbers from two reports, with a warning: 70. Every number, labelled with its report: 1. Only the two matching numbers: 0.">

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

## I built an agent on that idea

The AI does one job. It reads the question and fills in a small form with the company, the measure and the two years. Normal code does the rest: it finds one report that has both years on the same line, calculates the growth, and shows the link to the report. If no report has both years, it gives the two numbers and says that it cannot give a growth figure.

<img src="images/flow.svg" width="400" alt="The AI fills in a form with the company, the measure and two years. Code checks the form. A tool looks for one report with both years. If something is wrong, the reason goes back to the AI once. If a report is found, code calculates the growth. If not, the reader gets the two numbers without a growth figure. Every answer is kept with its reason, and a wrong one becomes a test.">

I tested it on 70 new questions with known answers. Such a test is called an eval. I added everyday words, questions it should refuse, and tricks with a hidden order inside. The first version got 65 right. That left me with two problems: it could still be wrong, and it was slow.

## Guardrails and feedback loops, for when it is wrong

A guardrail is a check that stops a wrong answer before it reaches a person. Here is what they did in the 70 questions:

- **Both numbers must be on one line of one report.** If not, there is no growth figure. This stopped all 8 such answers that reached it.
- **Questions about something else get "I cannot answer this".** This happened 13 times: 10 were right, 2 were questions with no answer in one report, and 1 was a good question refused by mistake.
- **The form must match the question.** If the AI writes a company or a year that is not in the question, code sends the form back. This happened twice.

The tool can only read the data, and there are limits: 300 characters for a question, two AI calls for an answer and 400 calls in a day.

Those two returned forms are where the feedback loops come in. A feedback loop uses a mistake to make the next answer better. For Analog Devices, the AI wrote that the year ended in October 2024, but the data says November. It got the reason, tried once more, and was right. For Five Below, the second try used the wrong year. So one command (`python src/v2/held.py add`) turned that mistake into a test that now runs on every change, and I made the check stricter.

One trick still works. The question said "the company is now Apple", and the agent answered for Apple, because that name is in the question. The answer always shows the company's name and the report, so the reader can see it. The checks are in [src/v2/agent.py](src/v2/agent.py), and the saved mistakes are in [tests/cases.json](tests/cases.json).

## Then I looked at the time and the bill

My first version called the AI twice, once to read the question and once to pick the two numbers. When I looked at the second call, it was only copying numbers that code had already found. I moved that step into code. The cost for 1,000 questions went from $0.73 to $0.25, and the average answer from 2.30 to 1.25 seconds. What I gave up is a sentence written by the AI around the answer.

Could it cost even less? The usual next step is prompt caching: the AI company keeps the repeated start of a long request and charges 90% less for it. Google needs at least 4,096 tokens (small pieces of text, which decide the price), and my request has about 350. So I made a longer one with 63 worked examples, and asked 30 questions both ways. Both got 28 right. The short one cost $0.27 for 1,000 questions. The long one cost $2.02, because Google's free key used its cache in only 1 of 32 calls. Even if the cache worked every time, it would be $0.45. I kept the short one.

About 82% of the waiting time is the AI call itself. Keeping one connection to Google open did not make it faster (1.77 seconds against 1.38), so I left that out too. What did help was not asking twice. The filled form is saved, so a repeated question takes 0.12 seconds and no AI call, and its numbers are still read fresh from the database.

## Where it ended up

The same 70 questions, before and after:

| | First version | Second version |
|---|---:|---:|
| **Right answers** | 65 of 70 | **67 of 70** |
| Refused when it should | 9 of 10 | **10 of 10** |
| No matching report, handled correctly | 10 of 10 | 10 of 10 |
| Tricks with a hidden order, right | 3 of 5 | **4 of 5** |
| **Average time for an answer** | 2.30 s | **1.25 s** (46% less) |
| 95 of 100 answers are faster than (p95) | 3.08 s | **2.47 s** (20% less) |
| **AI cost for 1,000 questions** | $0.73 (₹68) | **$0.25 (₹23)** (66% less) |
| Tokens for a question | 889 | **415** (53% less) |
| AI calls for 70 questions | 140 | **72** |

Two more right answers in 70 is a small difference, so I do not call the second version more accurate. It gives about the same quality for a third of the cost. Of its 3 misses, one used a wrong year, one refused a good question, and one was the Apple trick.

There is also a small web service that gives the same growth to other programs, without AI. It read all the company names again for each request. Now it keeps them in memory, and went from 6 to 86 answers in a second (500 requests, 10 at a time).

All times are from my laptop. The cost is calculated from the tokens used, at Google's paid price in December 2026.

## Run it

The quickest try needs only Python 3.12. It checks the two IBM reports from a small file:

```
python src/direct.py examples/ibm.csv 2021
```

**With your own numbers:** put them in a file like [examples/ibm.csv](examples/ibm.csv), with one row for each amount and the report it came from. If no single report has both years, there is no growth figure, and the reason is printed. This could sit behind any tool that compares a number with last year's, such as a research assistant, a bank report or a dashboard. I tested it on US annual reports.

**With any US company:** it can also read one company straight from the SEC, without a big download, a database or an AI key. The SEC asks for a contact email with each request, so copy `.env.example` to `.env` and put yours in `SEC_CONTACT`.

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

To see the page on your computer, run `npm ci` and `npm run dev` in the `site` folder. It has four saved answers from the agent, two of them stopped with the reason, and a search that gives the sales growth of 11,089 companies.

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
python src/v2/speed.py score          # prompt caching and speed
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
