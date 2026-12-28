import counts from "../../results/page_counts.json";
import reasons from "../../results/reasons.json";
import { Agent } from "./Agent";
import { AiTest } from "./AiTest";
import { Checks } from "./Checks";
import { Cost } from "./Cost";
import { TakeOut } from "./TakeOut";
import { change } from "./format";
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

const hundred = Math.round((trend.newest / trend.of) * 100);
const item = IBM.reversed[0];

/** 100 companies, with the affected ones marked */
function Hundred({ hits }: { hits: number }) {
  return (
    <svg className="hundred" viewBox="0 0 396 96" role="img" aria-label={`${hits} of 100 companies`}>
      {Array.from({ length: 100 }, (_, i) => <rect key={i} className={i < hits ? "hit" : ""} x={Math.floor(i / 5) * 20} y={(i % 5) * 20} width="16" height="16" rx="4" />)}
    </svg>
  );
}

export function App() {
  return (
    <>
      <header className="nav">
        <b>The fall that never happened</b>
        <nav aria-label="Parts of this page"><a href="#why">Why</a><a href="#test">The test</a><a href="#agent">My agent</a><a href="#checks">Checks</a><a href="#cost">Time and cost</a><a className="pill" href="#check">Try a company</a></nav>
      </header>
      <main>
        <section className="tile first">
          <h1>AI can say a company's sales fell when they grew</h1>
          <p className="lead">It happens when the AI takes numbers from two different yearly reports. Here is an example with IBM.</p>
          <div className="talk">
            <p className="asked">Did IBM's sales grow in 2021?</p>
            <div className="replies">
              <div className="wrong"><p>An AI, given two reports mixed</p><b>{change(item.mixed)}</b><em>✕ Wrong</em></div>
              <div className="right"><p>The AI agent I built</p><b>{change(item.same)}</b><em>✓ Right</em></div>
            </div>
          </div>
          <p className="note">Both answers are real, and both use Gemini 3.5 Flash-Lite, an AI model by Google. My agent took both years from one report. Code worked out the two percentages.</p>
        </section>

        <section className="tile grey" id="why">
          <h2>Why was the first answer wrong?</h2>
          <p className="lead">In 2021, IBM split off a business called Kyndryl. The first 2020 number still has Kyndryl in it. Take it out and see.</p>
          <TakeOut item={item} />
        </section>

        <section className="tile">
          <h2>What is the right way?</h2>
          <p className="lead">Take both years from one report. When a business leaves, the next report also gives the older year again without it.</p>
          <Reports company={IBM.id} name={IBM.name} item={item} />
          <details>
            <summary>More about this example</summary>
            <p>Both 2020 numbers were correct when they were printed. IBM as a whole did get smaller. About 1 point of the 3.9% is new sales to Kyndryl, which is now a customer.</p>
            <p>$18.44 billion is the difference between the two 2020 numbers. It is not the same as the sales that Kyndryl reports for itself.</p>
            <p>I looked for the reason in {reasons.length} large cases like this. In {sold}, the company had sold, separated or closed a business. In four, a business was added back or merged in, or an accounting rule changed. One report did not name the reason. A script found the possible sentences, and two AI models chose and checked them.</p>
          </details>
        </section>

        <section className="tile grey">
          <h2>Is it only IBM?</h2>
          <p className="lead">No. About {hundred} in 100 US companies have at least one year where mixing reports turns growth into a fall, or a fall into growth.</p>
          <Hundred hits={hundred} />
          <p className="note">{trend.newest} of the {n(trend.of)} companies with ten years of sales, 2014 to 2023, when a tool takes the newest number for each year. When it takes the first number, as in the IBM example, it is {trend.first}. Both ways can mix two reports. For one company and one pair of years, it is about 1 in 100.</p>
          <details>
            <summary>What is counted</summary>
            <p>A year is wrong when the mixed amounts go up and a single report says down, or the other way round. These companies have at least nine yearly comparisons of revenue from 2014 to 2023.</p>
            <p>For one pair of years it is about 1%: {n(counts.newest.count)} of {n(counts.newest.of)} comparisons of revenue, operating income and net income. With the first amount printed for each year, as in the IBM example, it is {n(counts.first.count)}.</p>
            <p>Reports for 2025 are new, so few amounts have changed yet: the newest amounts are wrong in {recent["2025"].count} of {n(recent["2025"].of)}, and the first ones in {recent["2025"].first}. For 2023 it is {recent["2023"].count} of {n(recent["2023"].of)}.</p>
            <p>Two groups are not counted: years that follow a loss, because growth from a loss has no percentage, and {counts["two reports disagree, left out"]} cases where two reports each have both years and disagree on the direction. For those, the agent shows both answers.</p>
          </details>
        </section>

        <AiTest />

        <Agent />

        <Checks />

        <Cost />

        <section className="tile" id="check">
          <h2>Try another company</h2>
          <p className="lead">Type a company, or a question such as "Did Apple's sales grow in 2023?" The answers for {n(counts.companies)} US companies were worked out by code, so no AI runs here.</p>
          <Search start={dollarTree as unknown as Company} />
        </section>

        <section className="tile grey">
          <h2>Where can this be used?</h2>
          <p className="lead">In any tool that compares a number with last year's: research assistants, bank reports, dashboards.</p>
          <p className="body near">The check also works alone. Give it a file with each number and the report it came from. It needs only Python, and nothing is sent anywhere.</p>
          <pre><code>python src/direct.py examples/ibm.csv 2021</code></pre>
          <p className="note">Tested with US annual reports. The <a href="https://github.com/saanviv812/fall-that-never-happened#run-it">README</a> shows how to add your own numbers.</p>
        </section>
      </main>

      <footer>
        <p className="by">Made by Saanvi Varma</p>
        <p><a href="https://github.com/saanviv812/fall-that-never-happened">Code and full results on GitHub</a></p>
        <p>The data is from annual reports (form 10-K) that US companies filed with the SEC, the US stock market regulator, up to October 2026. This page is not investment advice, and no company named here took part.</p>
        <p>Taking both years from one report solves the problem when a business is sold. When a company buys a business, its growth still includes what it bought.</p>
        <p>Paid databases such as Compustat keep changed amounts, and open tools work on this too: <a href="https://github.com/arhancanli/canli-fundamentals-mcp">canli-fundamentals-mcp</a> and <a href="https://github.com/Arnavdsp/edgar-mcp">edgar-mcp</a> track them, and <a href="https://github.com/cyanheads/secedgar-mcp-server">secedgar-mcp-server</a> adds a warning with the matching older number. The idea of testing a warning came from there.</p>
        <p>Built with Python, Postgres, Docker, LangGraph, an MCP tool server, FastAPI, Gemini, React, TypeScript and Recharts.</p>
      </footer>
    </>
  );
}
