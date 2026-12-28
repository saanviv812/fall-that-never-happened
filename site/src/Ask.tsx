import { useState } from "react";
import saved from "../../results/agent_examples.json";

/** "2022-02-22" is easier to read as "22 February 2022" */
const dates = (s: string) => s.replace(/\d{4}-\d\d-\d\d/g, (d) => new Date(`${d}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }));
const asked = dates(saved[0].asked);

/** One line of the answer. A web address becomes a link. */
function Line({ text }: { text: string }) {
  const url = text.match(/https:\S+/)?.[0];
  if (!url) return <p>{dates(text)}</p>;
  const before = dates(text.replace(url, "").replace(/,? $/, ""));
  return <p>{before}{before && ", "}<a href={url}>{before ? "report" : "Open the report"}</a></p>;
}

/** Real answers from the agent, saved by src/examples.py */
export function Ask() {
  const [at, setAt] = useState(0);
  const [first, ...more] = saved[at].answer;
  const [who, growth] = first.split(/: (?=Up|Down)/);
  return (
    <div className="card ask">
      <h3>Pick a question</h3>
      <p className="chips" role="group" aria-label="Questions for the agent">
        {saved.map((s, i) => <button key={s.question} className="chip" aria-pressed={i === at} onClick={() => setAt(i)}>{s.question}</button>)}
      </p>
      <div className="reply" aria-live="polite">
        {growth ? <><b>{growth}</b><p>{dates(who)}</p></> : <><em>Stopped, with the reason</em><p>{dates(first)}</p></>}
        {more.map((line) => <Line key={line} text={line} />)}
      </div>
      <p className="note">Saved answers from my agent, {asked}.</p>
    </div>
  );
}
