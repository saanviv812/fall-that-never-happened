import v2 from "../../results/v2.json";
import flow from "../../images/flow.svg";

const [old, now, again] = [v2["version 1"], v2["version 2"], v2["asked again"]];
const less = (a: number, b: number) => `${Math.round((1 - b / a) * 100)}% less`;
const cost = (v: typeof old) => `$${v["dollars per 1,000 questions"].toFixed(2)}`;
const SCORES: [string, string, string, string][] = [
  ["Right answers", `${old.right} of ${v2.questions}`, `${now.right} of ${v2.questions}`, ""],
  ["Average time for an answer", `${old["average seconds"]} s`, `${now["average seconds"]} s`, less(old["average seconds"], now["average seconds"])],
  ["Slowest 5% take more than", `${old["p95 seconds"]} s`, `${now["p95 seconds"]} s`, less(old["p95 seconds"], now["p95 seconds"])],
  ["AI cost for 1,000 questions", `${cost(old)} (₹${old["rupees per 1,000 questions"].toFixed(0)})`, `${cost(now)} (₹${now["rupees per 1,000 questions"].toFixed(0)})`, less(old["dollars per 1,000 questions"], now["dollars per 1,000 questions"])],
];

export function Agent() {
  return (
    <section className="tile grey" id="agent">
      <h2>How does my agent stay right?</h2>
      <p className="lead">The AI only reads the question. Normal code finds the report and does the maths.</p>
      <ol className="steps">
        <li><b>The AI reads the question</b><span>It writes down the company and the two years.</span></li>
        <li><b>Code finds one report</b><span>It must have both years. If none has, the agent says so and gives no growth.</span></li>
        <li><b>Code calculates</b><span>The answer comes with a link to the report.</span></li>
      </ol>
      <div className="wide scores"><table>
        <caption>My first version and my second, on the same {v2.questions} new questions</caption>
        <thead><tr><td /><th scope="col">First</th><th scope="col">Second</th><td /></tr></thead>
        <tbody>{SCORES.map(([name, a, b, c]) => <tr key={name}><th scope="row">{name}</th><td>{a}</td><td><b>{b}</b></td><td>{c}</td></tr>)}</tbody>
      </table></div>
      <p className="note">In the first version, the AI was called twice for each question. In the second, code does the second part. A question asked again takes {again["average seconds"]} seconds and no AI. Cost is at Google's paid price, December 2026.</p>
      <details>
        <summary>What stops a wrong answer, and how it learns</summary>
        <img className="flow" src={flow} width="400" height="640" loading="lazy" alt="The AI fills in a form with the company, the measure and two years. Code checks the form. A tool looks for one report with both years. If something is wrong, the reason goes back to the AI once. If a report is found, code calculates the growth. If not, the reader gets the two numbers without a growth figure. Every answer is kept with its reason, and a wrong one becomes a test." />
        <p><b>Checks that stop a wrong answer (guardrails).</b> Code checks that the company and years are the ones in the question, that both numbers are on one line of one report, and that the question is about growth at all. In the {v2.questions} questions, {Object.values(v2["checks in version 2"]["stopped or no figure"]).reduce((a, b) => a + b, 0)} answers were given without a growth figure. In one of these, a good question was refused.</p>
        <p><b>Learning from mistakes (feedback loops).</b> If the form is wrong, the AI gets the reason and one more try. This happened {v2["checks in version 2"]["sent back to the AI"]} times and fixed {v2["checks in version 2"]["right after being sent back"]}. Every answer is also saved with its reason, and one command turns a mistake into a test that runs on every change.</p>
        <p><b>The three misses.</b> One answer used the wrong year. It is now a test, and the check is stricter. One good question was refused. In one trick question, a hidden order changed the company to Apple, and the agent answered for Apple. The answer always shows the company's name, so the reader can see this.</p>
        <p>The data has 608,188 amounts from 13,609 companies.</p>
      </details>
    </section>
  );
}
