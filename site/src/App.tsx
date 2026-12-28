import { useState } from "react";
import counts from "../../results/page_counts.json";
import reasons from "../../results/reasons.json";
import { Agent } from "./Agent";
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
    <svg className="companies" viewBox={`0 0 ${across * 10} ${down * 10}`} role="img" aria-label={`${trend.newest} of ${n(trend.of)} companies have at least one year with a wrong direction.`}>
      <path className="hit" d={path(0, trend.newest)} />
      <path d={path(trend.newest, trend.of)} />
    </svg>
  );
}

export function App() {
  const [one, setOne] = useState(false);
  return (
    <>
      <header className="top">
        <b>The fall that never happened</b>
        <nav aria-label="Parts of this page"><a href="#agent">The agent</a><a href="#check">Check a company</a><a href="#test">The AI test</a></nav>
      </header>
      <main>
        <section className="band first">
          <h1>The fall that never happened</h1>
          <p className="lead">IBM separated its Kyndryl business in 2021. If an AI agent mixes two of its reports, growth becomes a fall.</p>
          <Compare company={IBM.id} name={IBM.name} item={IBM.reversed[0]} part="Left out with Kyndryl" one={one} onSwitch={setOne} />
          <p className="small">The business that IBM kept grew 3.9%, about 1 point of it from new sales to Kyndryl. IBM as a whole is smaller. Both 2020 numbers were correct when they were filed.</p>
        </section>

        <Agent />

        <section className="band mist" id="check">
          <h2>Check a company</h2>
          <Search start={dollarTree as unknown as Company} />
        </section>

        <section className="band">
          <h2>Mixing reports gives {trend.newest} of {n(trend.of)} companies a wrong direction</h2>
          <p className="lead">Ten years of revenue, with the newest number reported for each year</p>
          <Companies />
          <p className="legend"><span className="hit">{trend.newest} companies with at least one wrong direction</span><span>{n(trend.of - trend.newest)} with none</span></p>
          <p className="small">For one pair of years it is about 1%: {n(counts.newest.count)} of {n(counts.newest.of)} for revenue, operating income and net income. With the first reported numbers, as in the IBM example, it is {n(counts.first.count)}.</p>
          <details>
            <summary>What is counted, and why it happens</summary>
            <p>Each square is a company with at least nine yearly comparisons from 2014 to 2023. A wrong direction means that the mixed numbers go up when a single report says down, or the other way round. A changed number is usually normal accounting, not a mistake.</p>
            <p>The newest numbers go wrong when a new report shows only some of the old years again. Pfizer separated its Upjohn business in 2020. The new report left Upjohn out of 2018, but 2017 was too old to be in it.</p>
            <p>For 2025, the newest numbers are wrong in only {recent["2025"].count} of {n(recent["2025"].of)}, and the first reported numbers in {recent["2025"].first}. For 2023, which has had more time to change, the newest numbers are wrong in {recent["2023"].count} of {n(recent["2023"].of)}.</p>
            <p>Two groups are not counted: years that follow a loss, because growth from a loss has no percentage, and {counts["two reports disagree, left out"]} cases where two reports each show both years and still disagree on the direction. For those, the agent shows both answers.</p>
          </details>
        </section>

        <AiTest />

        <section className="band mist">
          <h2>Why last year's number changes</h2>
          <p className="lead">In {sold} of {reasons.length} large cases, the company had sold, separated or closed a business</p>
          <p className="small">One report leaves out a business that was sold, but it does not remove the effect of one that was bought. RTX is up 24.8% for 2020 because it merged with Raytheon. Without such changes, its sales fell by $10.4 billion.</p>
          <details>
            <summary>The other five cases, and how the reasons were found</summary>
            <p>In four, a business was added back or merged in, or an accounting rule changed. One report did not name the reason.</p>
            <p>A script found the possible sentences in each report, and two AI models chose and checked them. For these companies, the search above also shows the company's own sentence.</p>
          </details>
        </section>
      </main>

      <footer>
        <p>The data is from annual reports (form 10-K) that US companies filed with the SEC, up to October 2026. This page is not investment advice, and no company named here took part.</p>
        <p>Paid databases such as Compustat already keep restated numbers. This project measures the problem for AI agents that read the SEC's free data. Open tools also work on it: <a href="https://github.com/arhancanli/canli-fundamentals-mcp">canli-fundamentals-mcp</a> and <a href="https://github.com/Arnavdsp/edgar-mcp">edgar-mcp</a> track changed numbers. <a href="https://github.com/cyanheads/secedgar-mcp-server">secedgar-mcp-server</a> adds a warning that also gives the matching older number. My test used a simpler warning without that number, so it says nothing about how their tool does.</p>
        <p>Built with Python, Postgres, Docker, LangGraph, an MCP tool server, FastAPI, Gemini, React and TypeScript. Made by Saanvi Varma.</p>
      </footer>
    </>
  );
}
