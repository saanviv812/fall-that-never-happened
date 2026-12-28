import examples from "../../results/agent_examples.json";

const LINK = /https:\/\/\S+/;
const day = (d: string) => new Date(d + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

/** One line of a saved answer, with its address shown as a link */
function Line({ text }: { text: string }) {
  const url = text.match(LINK)?.[0];
  const words = text.replace(LINK, "").replace(/, $/, "").replace(/\d{4}-\d\d-\d\d/g, day);
  const [, title, growth] = words.match(/^(.*): ((?:Up|Down|No change).*)$/) ?? [];
  if (growth) return <><p className="about">{title}</p><p className="grown">{growth}</p></>;
  return <p>{words}{url && <>{words && ". "}<a href={url}>Open the report</a></>}</p>;
}

export function Agent() {
  return (
    <section className="band" id="agent">
      <h2>I built an AI agent that avoids this mistake</h2>
      <p className="lead">It shows growth only when one report has both years.</p>
      <div className="chats">
        {examples.map((e) => (
          <div key={e.question} className="chat">
            <p className="asked">{e.question}</p>
            <div className={`answer ${/: (Up|Down|No change)/.test(e.answer[0]) ? "" : "none"}`}>{e.answer.map((line) => <Line key={line} text={line} />)}</div>
          </div>
        ))}
      </div>
      <p className="note">Real answers, saved on {day(examples[0].asked)}.</p>
      <details>
        <summary>How the agent works</summary>
        <ol>
          <li>The AI model finds the company, the measure and the two years in the question.</li>
          <li>The tool looks in 608,188 reported values for one annual report that has both years on the same line.</li>
          <li>The AI model picks the two numbers. It does not calculate.</li>
          <li>Code checks that both numbers are from one report, and calculates the growth.</li>
        </ol>
      </details>
    </section>
  );
}
