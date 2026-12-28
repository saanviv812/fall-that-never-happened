import counts from "../../results/page_counts.json";
import reasons from "../../results/reasons.json";
import { Agent } from "./Agent";
import { AiTest } from "./AiTest";
import { Answers } from "./Answers";
import { Fall, History } from "./charts";
import ibm from "./examples/ibm.json";
import dollarTree from "./examples/dollar-tree.json";
import { Reports } from "./Reports";
import { Search } from "./Search";
import type { Company } from "./types";

const IBM = { ...(ibm as unknown as Company), name: "IBM" };
const n = (v: number) => v.toLocaleString("en-US");
const trend = counts["revenue trend 2014 to 2023"];
const recent = counts["newest by year"];
const sold = reasons.filter((r) => r.kind?.includes("sold")).length;

export function App() {
  return (
    <>
      <header className="nav">
        <b>The fall that never happened</b>
        <nav aria-label="Parts of this page"><a href="#why">Why</a><a href="#test">The AI test</a><a href="#agent">The agent</a><a className="pill" href="#check">Try a company</a></nav>
      </header>
      <main>
        <section className="tile dark first">
          <h1>Did IBM's sales fall in 2021?</h1>
          <p className="lead">An AI that mixes two of IBM's yearly reports says yes, by 22.1%. IBM's own report says they grew 3.9%.</p>
          <figure>
            <Fall />
            <p className="note" aria-hidden="true">Sales in dollars (B is billion). The scale does not start at zero.</p>
            <figcaption className="hidden">IBM's sales from 2016 to 2021. In the older reports, 2020 is $73.62 billion. In the report for 2021, 2020 is $55.18 billion and 2021 is $57.35 billion.</figcaption>
          </figure>
          <Answers item={IBM.reversed[0]} />
        </section>

        <section className="tile" id="why">
          <h2>Why are there two answers?</h2>
          <p className="lead">In 2021, IBM separated a business called Kyndryl. Its next report printed 2020 again, without Kyndryl.</p>
          <Reports company={IBM.id} name={IBM.name} item={IBM.reversed[0]} />
          <p className="body">So 2020 has two amounts, and both are correct. The mistake is to compare the old 2020, which has Kyndryl, with 2021, which does not.</p>
          <details>
            <summary>Did IBM get smaller?</summary>
            <p>As a whole, yes, because Kyndryl left. The business that IBM kept grew 3.9%, and about 1 point of that is new sales to Kyndryl.</p>
            <p>I looked for the reason in {reasons.length} large cases like this. In {sold}, the company had sold, separated or closed a business. In four, a business was added back or merged in, or an accounting rule changed. One report did not name the reason. A script found the possible sentences, and two AI models chose and checked them.</p>
          </details>
        </section>

        <section className="tile grey">
          <h2>Is it only IBM?</h2>
          <p className="lead">No. In ten years of sales, about {Math.round((trend.newest / trend.of) * 100)} in 100 US companies have a year that turns the wrong way.</p>
          <figure>
            <History />
            <figcaption className="note">Companies with at least one wrong year, by length of the history, if a tool uses the newest amount printed for each year. {n(trend.of)} companies.</figcaption>
          </figure>
          <details>
            <summary>What is counted</summary>
            <p>A year is wrong when the mixed amounts go up and a single report says down, or the other way round. These companies have at least nine yearly comparisons of revenue from 2014 to 2023, and the chart looks back from 2023.</p>
            <p>For one pair of years it is about 1%: {n(counts.newest.count)} of {n(counts.newest.of)} comparisons of revenue, operating income and net income. With the first amount printed for each year, as in the IBM example, it is {n(counts.first.count)}.</p>
            <p>Reports for 2025 are new, so few amounts have changed yet: the newest amounts are wrong in {recent["2025"].count} of {n(recent["2025"].of)}, and the first ones in {recent["2025"].first}. For 2023 it is {recent["2023"].count} of {n(recent["2023"].of)}.</p>
            <p>Two groups are not counted: years that follow a loss, because growth from a loss has no percentage, and {counts["two reports disagree, left out"]} cases where two reports each have both years and disagree on the direction. For those, the agent shows both answers.</p>
          </details>
        </section>

        <AiTest />

        <Agent />

        <section className="tile grey" id="check">
          <h2>Try another company</h2>
          <p className="lead">{n(counts.companies)} US companies, from their own yearly reports</p>
          <Search start={dollarTree as unknown as Company} />
        </section>
      </main>

      <footer>
        <p>The data is from annual reports (form 10-K) that US companies filed with the SEC, the US stock market regulator, up to October 2026. This page is not investment advice, and no company named here took part.</p>
        <p>One report leaves out a business that was sold. It does not remove the effect of a business that was bought.</p>
        <p>Paid databases such as Compustat already keep changed amounts. Open tools also work on this: <a href="https://github.com/arhancanli/canli-fundamentals-mcp">canli-fundamentals-mcp</a> and <a href="https://github.com/Arnavdsp/edgar-mcp">edgar-mcp</a> track them, and <a href="https://github.com/cyanheads/secedgar-mcp-server">secedgar-mcp-server</a> adds a warning that also gives the matching older number. My test used a simpler warning without that number, so it says nothing about how their tool does.</p>
        <p>Built with Python, Postgres, Docker, LangGraph, an MCP tool server, FastAPI, Gemini, React, TypeScript and Recharts. Made by Saanvi Varma.</p>
      </footer>
    </>
  );
}
