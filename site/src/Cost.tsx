import service from "../../results/service.json";
import speed from "../../results/speed.json";
import v2 from "../../results/v2.json";
import { Near, Track } from "./Near";

const [old, now, again] = [v2["version 1"], v2["version 2"], v2["asked again"]];
const dollars = (v: number) => `$${v.toFixed(2)}`;
const thousand = "dollars per 1,000 questions";
const SCORES = [
  { value: `${now["average seconds"]} s`, name: "average time for an answer", before: `${old["average seconds"].toFixed(2)} s` },
  { value: `${now["p95 seconds"]} s`, name: "95 of 100 answers are faster than this", before: `${old["p95 seconds"]} s` },
  { value: dollars(now[thousand]), name: "AI cost for 1,000 questions", before: dollars(old[thousand]) },
  { value: `${now.right} of ${v2.questions}`, name: "answers right", before: `${old.right}` },
];
const [short, long] = [speed["new connection"], speed["long prompt with caching"]];
const CACHE: [string, number][] = [
  ["My short request", short[thousand]],
  ["Long request, if the cache worked every time", speed["long prompt, calculated with every example from the cache"][thousand]],
  ["Long request, as measured", long[thousand]],
];
const most = Math.max(...CACHE.map(([, v]) => v));

/** What cost time and money, what was changed, and what was left out */
export function Cost() {
  return (
    <section className="tile grey" id="cost">
      <h2>What was slow and costly?</h2>
      <p className="lead">My first version called the AI twice for each question. The second call was only copying two numbers, so I gave that work to code.</p>
      <ul className="scores four">
        {SCORES.map((s) => <li key={s.name}><b>{s.value}</b><span>{s.name}</span><small>First version: {s.before}</small></li>)}
      </ul>
      <p className="note">Both versions got the same {v2.questions} new questions. They include everyday words, tricks and questions with no answer, so the score is for a different test from the one above. Of the 3 misses, one used a wrong year, one was a good question that was refused, and one was a trick question that changed the company.</p>

      <h3>Would prompt caching cost less?</h3>
      <p className="body near">Prompt caching means that the AI company keeps the repeated start of a long request and charges 90% less for it. My request was too short for this. So I made it longer, with 63 worked examples, and asked {speed.questions} questions both ways.</p>
      <div className="bars">
        {CACHE.map(([name, value]) => <div key={name}><p><span>{name}</span><b>{dollars(value)} for 1,000 questions</b></p><Near height={28}><Track row={{ name, count: value, of: most }} color="var(--ibm)" /></Near></div>)}
      </div>
      <p className="body near">Both got {long.right} of {speed.questions} right. So I kept the short request. When somebody asks the same question again, the agent uses the form it saved: {again["average seconds"]} seconds, and no AI.</p>
      <details>
        <summary>How this was measured</summary>
        <p>All times are from my laptop, with Gemini 3.5 Flash-Lite. The cost is at Google's paid price in December 2026. I used the free key, where Google used its cache in {long["calls with a cache hit"]} of {long["AI calls"]} calls. The middle bar is calculated from the price of cached text.</p>
        <p>About {Math.round(short["share of time in the AI call"] * 100)}% of the time for an answer is the AI call. I also tried to keep one connection to Google open. It was not faster ({speed["open connection"]["average seconds"]} seconds against {short["average seconds"]}), so I left it out.</p>
        <p>The first version used {old["tokens per question"]} tokens for a question and the second uses {now["tokens per question"]}. A token is a small piece of text, and the price depends on how many are read and written.</p>
        <p>A small web service gives the same growth to other programs, without AI. It read all company names again for each request. Now it keeps them in memory, and went from {Math.round(service.before["requests per second"])} to {Math.round(service.after["requests per second"])} answers in a second, with {service.after.requests} requests, 10 at a time.</p>
      </details>
    </section>
  );
}
