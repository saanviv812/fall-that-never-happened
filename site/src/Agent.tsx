import { Ask } from "./Ask";

export function Agent() {
  return (
    <section className="tile grey" id="agent">
      <h2>How does my agent work?</h2>
      <p className="lead">An agent is an AI that can use tools to finish a job. In mine, the AI only reads the question. Normal code finds the report and does the maths.</p>
      <ol className="steps">
        <li><b>The AI reads the question</b><span>It writes down the company and the two years.</span></li>
        <li><b>Code finds one report</b><span>It must have both years. If none has, the agent says so and gives no growth.</span></li>
        <li><b>Code calculates</b><span>The answer comes with a link to the report.</span></li>
      </ol>
      <Ask />
    </section>
  );
}
