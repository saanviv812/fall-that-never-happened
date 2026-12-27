import census from "../../results/census.json";
import { AiTest } from "./AiTest";
import { Compare } from "./Compare";
import ibm from "./examples/ibm.json";
import rtx from "./examples/rtx.json";
import reasons from "../../results/reasons.json";
import { Search } from "./Search";
import type { Company } from "./types";

const IBM = { ...(ibm as unknown as Company), name: "IBM" };
const n = (v: number) => v.toLocaleString("en-US");
const all = census.rules.all;
const trend = census["companies with a false direction in a revenue trend"]["2014 to 2023"];
const sold = reasons.filter((r) => r.kind?.includes("sold")).length;
const wrong = all["latest wrong_direction"];

/** One small column for each company */
function Companies() {
  const down = 22;
  const across = Math.ceil(trend.of / down);
  const mark = (i: number) => `M${Math.floor(i / down) * 10} ${(i % down) * 10}h7v7h-7z`;
  const path = (from: number, to: number) => Array.from({ length: to - from }, (_, i) => mark(from + i)).join("");
  return (
    <svg className="companies" viewBox={`0 0 ${across * 10} ${down * 10}`} role="img" aria-label={`${trend.latest} of ${n(trend.of)} companies are marked.`}>
      <path className="hit" d={path(0, trend.latest)} />
      <path d={path(trend.latest, trend.of)} />
    </svg>
  );
}

export function App() {
  return (
    <main>
      <section className="first">
        <div>
          <h1>The fall that never happened</h1>
          <p>IBM reported its 2020 revenue twice. The second number is smaller, because by then IBM had separated its Kyndryl business. An AI agent that uses the first number says revenue fell in 2021. Inside IBM's 2021 report, which has both years, revenue grew.</p>
        </div>
        <Compare company={IBM.id} name={IBM.name} item={IBM.reversed[0]} />
      </section>

      <section>
        <h2>{trend.latest} of {n(trend.of)} companies have at least one wrong direction in ten years of revenue</h2>
        <Companies />
        <p>Each square is one company with at least nine yearly comparisons in that time. For each year, 2014 to 2023, I took the newest number the company had reported. In the marked companies, at least one year then goes up when the company's own report says down, or the other way round.</p>
        <p>Counting each pair of years separately, for revenue, operating income and net income together, the direction is wrong in {n(wrong.count)} of {n(wrong.of)} cases, or {(wrong.share * 100).toFixed(1)}%. Taking the first reported number has the same problem, in {n(all["first wrong_direction"].count)} of them.</p>
      </section>

      <AiTest />

      <section>
        <h2>Why last year's number changes</h2>
        <p>I read the reports of {reasons.length} large companies where mixing two reports reverses the direction of revenue. In {sold} of them, the company had sold, separated or closed a business, and took it out of last year's number too.</p>
        <p>In four others, a business was added back or merged in, or an accounting rule changed. One report did not give a reason. The company's own sentence is shown under its drawing below.</p>
      </section>

      <section>
        <h2>Check a company</h2>
        <Search start={rtx as unknown as Company} />
      </section>

      <section className="how">
        <h2>How the agent answers a growth question</h2>
        <ol>
          <li><b>The AI model</b> reads the question and finds the company, the measure and the two years.</li>
          <li><b>The tool</b> looks in a database of 608,188 reported values for one annual report that has both years.</li>
          <li><b>Code</b> calculates the growth. The AI model never does the arithmetic.</li>
          <li><b>The answer</b> names the report. If no single report has both years, the tool says that the two numbers may not be comparable.</li>
        </ol>
        <p>Built with Python, Postgres, Docker, LangGraph, an MCP tool server, FastAPI, Gemini, React and TypeScript.</p>
      </section>

      <footer>
        <p>The data is from annual reports (form 10-K) that US companies filed with the SEC, up to October 2026. It covers revenue, operating income and net income. A changed number is usually normal accounting, for example after a part of the business is sold. This page is not investment advice, and no company named here took part.</p>
        <p>Made by Saanvi Varma.</p>
      </footer>
    </main>
  );
}
