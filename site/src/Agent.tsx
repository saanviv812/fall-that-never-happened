import examples from "../../results/agent_examples.json";
import { useState } from "react";
import flow from "../../images/flow.svg";

const CASES = ["One report has both years", "No report has both years"];
const LINK = /https:\/\/\S+/;
const day = (d: string) => new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** One line of a saved answer, with its address shown as a link */
function Line({ text }: { text: string }) {
  const url = text.match(LINK)?.[0];
  const words = text.replace(LINK, "").replace(/, $/, "").replace(/\d{4}-\d\d-\d\d/g, day);
  const [, title, growth] = words.match(/^(.*): ((?:Up|Down|No change).*)$/) ?? [];
  if (growth) return <><p>{title}</p><p className="grown">{growth}</p></>;
  return <p>{words}{url && <>{words && ". "}<a href={url}>Open the report</a></>}</p>;
}

export function Agent() {
  const [at, setAt] = useState(0);
  const { question, answer, asked } = examples[at];
  return (
    <section className="tile" id="agent">
      <h2>What did I build?</h2>
      <p className="lead">An AI agent that takes both years from one report. If no report has both, it says so.</p>
      <p className="chips" role="group" aria-label="Examples">
        {examples.map((e, i) => <button key={e.question} className="chip" aria-pressed={i === at} onClick={() => setAt(i)}>{CASES[i]}</button>)}
      </p>
      <div className="chat" aria-live="polite">
        <p className="asked">{question}</p>
        <div className="answer">{answer.map((line) => <Line key={line} text={line} />)}</div>
      </div>
      <p className="note">A real answer from the agent, saved on {day(asked)}.</p>
      <details>
        <summary>How the agent works</summary>
        <img className="flow" src={flow} width="400" height="640" loading="lazy" alt="The AI fills in a form with the company, the measure and two years. Code checks the form. A tool looks for one report with both years. If something is wrong, the reason goes back to the AI once. If a report is found, code calculates the growth. If not, the reader gets the two numbers without a growth figure. Every answer is kept with its reason, and a wrong one becomes a test." />
        <p>The tool looks in 608,188 amounts from 13,609 companies. The AI never writes a number that the reader sees.</p>
      </details>
    </section>
  );
}
