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

const perHundred = (c: { count: number; of: number }) => Math.round((c.count / c.of) * 100);
const YEARLY = { count: counts.newest.count, of: counts.newest.of };
const HISTORY = { count: trend.newest, of: trend.of };

/** 100 small reports, with the wrong ones marked */
function Hundred({ hits, title, text }: { hits: number; title: string; text: string }) {
  return (
    <div className="hundred">
      <svg viewBox="0 0 198 118" role="img" aria-label={`${hits} of 100 marked`}>
        {Array.from({ length: 100 }, (_, i) => <rect key={i} className={i < hits ? "hit" : ""} x={(i % 20) * 10} y={Math.floor(i / 20) * 24} width="8" height="20" rx="1" />)}
      </svg>
      <h3>{title}</h3>
      <p>{text}</p>
    </div>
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
        <section className="band navy first">
          <h1>The fall that never happened</h1>
          <p className="lead">IBM's 2020 revenue is printed in two of its reports, with two different amounts. An AI agent that mixes the reports sees a fall. IBM's own report shows growth.</p>
          <Compare company={IBM.id} name={IBM.name} item={IBM.reversed[0]} notes={{ "0001558370-21-001489 0": "with Kyndryl", "0001558370-22-001584 0": "without Kyndryl", "0001558370-22-001584 1": "without Kyndryl" }} one={one} onSwitch={setOne} />
          <p className="small">IBM separated its Kyndryl business in 2021, so the newer report shows 2020 again without it. Both amounts were correct when they were filed. IBM as a whole is smaller now, and the business it kept grew. About 1 point of that growth is new sales to Kyndryl.</p>
        </section>

        <Agent />

        <section className="band mist" id="check">
          <h2>Check a company</h2>
          <Search start={dollarTree as unknown as Company} />
        </section>

        <section className="band">
          <h2>The longer the history, the more often it goes wrong</h2>
          <p className="lead">What happens if a data tool takes the newest number reported for each year</p>
          <div className="hundreds">
            <Hundred hits={perHundred(YEARLY)} title="Comparing two years" text={`About ${perHundred(YEARLY)} in 100 comparisons goes the wrong way: ${n(YEARLY.count)} of ${n(YEARLY.of)}.`} />
            <Hundred hits={perHundred(HISTORY)} title="Ten years of revenue" text={`About ${perHundred(HISTORY)} in 100 companies have at least one year going the wrong way: ${HISTORY.count} of ${n(HISTORY.of)}.`} />
          </div>
          <details>
            <summary>What is counted, and why it happens</summary>
            <p>The two-year count covers revenue, operating income and net income. With the first reported numbers, as in the IBM example, it is {n(counts.first.count)}. The ten-year count has companies with at least nine yearly comparisons of revenue from 2014 to 2023. A wrong direction means that the mixed numbers go up when a single report says down, or the other way round. A changed number is usually normal accounting, not a mistake.</p>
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
