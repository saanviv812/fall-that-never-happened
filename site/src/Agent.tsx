import v2 from "../../results/v2.json";
import { Ask } from "./Ask";
import flow from "../../images/flow.svg";

const [old, now, again] = [v2["version 1"], v2["version 2"], v2["asked again"]];
const cost = (v: typeof old) => `$${v["dollars per 1,000 questions"].toFixed(2)}`;
const SCORES = [
  { value: `${now.right} of ${v2.questions}`, name: "new questions right", before: `${old.right}` },
  { value: `${now["average seconds"]} s`, name: "average time for an answer", before: `${old["average seconds"]} s` },
  { value: cost(now), name: "AI cost for 1,000 questions", before: cost(old) },
];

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
      <ul className="scores">
        {SCORES.map((s) => <li key={s.name}><b>{s.value}</b><span>{s.name}</span><small>My first version: {s.before}</small></li>)}
      </ul>
      <p className="body">Of the 3 misses, one used a wrong year, one was a good question that the agent refused, and one was a trick question that changed the company.</p>
      <p className="note">These {v2.questions} questions are new. They include everyday words, tricks and questions with no answer, so this score cannot be compared with the test above. Cost is at Google's paid price, December 2026.</p>
      <details>
        <summary>How wrong answers are stopped</summary>
        <img className="flow" src={flow} width="400" height="640" loading="lazy" alt="The AI fills in a form with the company, the measure and two years. Code checks the form. A tool looks for one report with both years. If something is wrong, the reason goes back to the AI once. If a report is found, code calculates the growth. If not, the reader gets the two numbers without a growth figure. Every answer is kept with its reason, and a wrong one becomes a test." />
        <p><b>Checks that stop a wrong answer (guardrails).</b> Code checks that the company and years are the ones in the question, that both numbers are on one line of one report, and that the question is about growth at all. In the {v2.questions} questions, {Object.values(v2["checks in version 2"]["stopped or no figure"]).reduce((a, b) => a + b, 0)} answers were given without a growth figure. In one of these, a good question was refused.</p>
        <p><b>Learning from mistakes (feedback loops).</b> If the form is wrong, the AI gets the reason and one more try. This happened {v2["checks in version 2"]["sent back to the AI"]} times and fixed {v2["checks in version 2"]["right after being sent back"]}. Every answer is also saved with its reason, and one command turns a mistake into a test that runs on every change.</p>
        <p><b>After the test.</b> The wrong year is now a test, and the check is stricter. In the trick question, a hidden order changed the company to Apple, and the agent answered for Apple. The answer always shows the company's name, so the reader can see this.</p>
        <p><b>What made it faster.</b> In the first version, the AI was called twice for each question. The second call only copied two numbers, so now code does it. 95% of answers come within {now["p95 seconds"]} seconds, and it was {old["p95 seconds"]} before. A question asked again takes {again["average seconds"]} seconds and no AI.</p>
        <p>The data has 608,188 amounts from 13,609 companies.</p>
      </details>
    </section>
  );
}
