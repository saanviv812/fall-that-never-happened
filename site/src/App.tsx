import { useState } from "react";
import counts from "../../results/page_counts.json";
import reasons from "../../results/reasons.json";
import { AiTest } from "./AiTest";
import { Compare } from "./Compare";
import ibm from "./examples/ibm.json";
import dollarTree from "./examples/dollar-tree.json";
import { Search } from "./Search";
import type { Company } from "./types";

const IBM = { ...(ibm as unknown as Company), name: "IBM" };
const n = (v: number) => v.toLocaleString("en-US");
const trend = counts["revenue trend 2014 to 2023"];
const recent = counts["newest by year"];
const sold = reasons.filter((r) => r.kind?.includes("sold")).length;

/** One small column for each company */
function Companies() {
  const down = 22;
  const across = Math.ceil(trend.of / down);
  const mark = (i: number) => `M${Math.floor(i / down) * 10} ${(i % down) * 10}h7v7h-7z`;
  const path = (from: number, to: number) => Array.from({ length: to - from }, (_, i) => mark(from + i)).join("");
  return (
    <svg className="companies" viewBox={`0 0 ${across * 10} ${down * 10}`} role="img" aria-label={`${trend.newest} of ${n(trend.of)} companies are marked.`}>
      <path className="hit" d={path(0, trend.newest)} />
      <path d={path(trend.newest, trend.of)} />
    </svg>
  );
}

export function App() {
  const [one, setOne] = useState(false);
  return (
    <main>
      <section className="first">
        <div className="intro">
          <h1>The fall that never happened</h1>
          <p>IBM separated its Kyndryl business in 2021. If two of its reports are mixed, growth becomes a fall.</p>
        </div>
        <Compare company={IBM.id} name={IBM.name} item={IBM.reversed[0]} part="Kyndryl" one={one} onSwitch={setOne} />
        <div className="more">
          <p>The 2021 report showed 2020 again, without Kyndryl. The business that IBM kept grew 3.9%. IBM as a whole is smaller, and both 2020 numbers were correct when they were filed.</p>
          <p>I built an AI agent that takes both years from one report. I also counted how often mixing goes wrong, and tested if a warning stops an AI model.</p>
        </div>
      </section>

      <section>
        <h2>Mixing reports gives {trend.newest} of {n(trend.of)} companies a wrong direction in ten years of revenue</h2>
        <Companies />
        <p>Each square is one company with at least nine yearly comparisons from 2014 to 2023. I took the newest number reported for each year. In the marked companies, at least one year then goes up when a single report says down, or the other way round. A changed number is usually normal accounting, not a mistake.</p>
        <p>For one pair of years the rate is about 1%: {n(counts.newest.count)} of {n(counts.newest.of)}, for revenue, operating income and net income together. Using the first reported numbers, as in the IBM example, gives {n(counts.first.count)}.</p>
        <p>The newest numbers are almost always safe for the latest year, with {recent["2025"].count} wrong of {n(recent["2025"].of)} for 2025. Older years have had more time to change: {recent["2023"].count} of {n(recent["2023"].of)} for 2023.</p>
        <p>This happens when a new report shows only some of the old years again. Pfizer separated its Upjohn business in 2020. The new report left Upjohn out of 2018, but 2017 was too old to be in it. So the newest 2018 number has no Upjohn, and the newest 2017 number still has it.</p>
      </section>

      <AiTest />

      <section>
        <h2>Why last year's number changes</h2>
        <p>I looked for the reason in the reports of {reasons.length} large companies where mixing two reports reverses the direction of revenue. A script found the possible sentences, one AI model chose the sentence, and another checked it against the numbers. In {sold} of them, the company had sold, separated or closed a business, and its new report left it out of last year too.</p>
        <p>In four others, a business was added back or merged in, or an accounting rule changed. One report did not give a reason. For these companies, "Both years from one report" below also shows the company's own sentence.</p>
        <p>One report removes a business that was sold, but not the effect of one that was bought. RTX is up 24.8% for 2020 inside one report, because it merged with Raytheon. The same report says that without such changes, sales fell by $10.4 billion.</p>
      </section>

      <section>
        <h2>Check a company</h2>
        <Search start={dollarTree as unknown as Company} />
      </section>

      <section className="how">
        <h2>How the agent answers a growth question</h2>
        <ol>
          <li><b>The AI model</b> reads the question and finds the company, the measure and the two years.</li>
          <li><b>The tool</b> looks in a database of 608,188 reported values for one annual report that has both years.</li>
          <li><b>The AI model</b> picks the two numbers. It does not calculate.</li>
          <li><b>Code</b> checks that both numbers are in one report, calculates the growth and names the report. If no report has both years, the reader gets the two numbers and no growth figure.</li>
        </ol>
        <p>The check for one report was added after the AI test above, so it is not part of that result.</p>
        <p>Built with Python, Postgres, Docker, LangGraph, an MCP tool server, FastAPI, Gemini, React and TypeScript.</p>
      </section>

      <footer>
        <p>The data is from annual reports (form 10-K) that US companies filed with the SEC, up to October 2026. A changed number is usually normal accounting. This page is not investment advice, and no company named here took part.</p>
        <p>Paid databases such as Compustat already keep restated numbers. This project measures the problem for AI agents that read the SEC's free data. Open tools also work on it: <a href="https://github.com/arhancanli/canli-fundamentals-mcp">canli-fundamentals-mcp</a> and <a href="https://github.com/Arnavdsp/edgar-mcp">edgar-mcp</a> track changed numbers. <a href="https://github.com/cyanheads/secedgar-mcp-server">secedgar-mcp-server</a> adds a warning that also gives the matching older number. My test used a simpler warning without that number, so it says nothing about how their tool does.</p>
        <p>Made by Saanvi Varma.</p>
      </footer>
    </main>
  );
}
