import main from "../../results/main.json";

type Cell = Record<string, number | { count: number; of: number }>;
const groups = main.groups as unknown as Record<string, Record<string, Cell>>;
const of = (group: string, reply: string, what: string) => groups[group][reply][what] as { count: number; of: number };
const REPLIES: [string, string][] = [
  ["warning", "The newest number for each year, with a warning"],
  ["all_versions", "Every number reported for both years"],
  ["matched_pair", "Both years from one report"],
];
const [newest, first] = ["latest rule misleads", "first rule misleads"];

export function AiTest() {
  const wrong = of(newest, "warning", "false direction");
  const warned = groups[newest].warning["false direction, reader warned"] as number;
  return (
    <section>
      <h2>The AI repeated the warning and still gave the wrong direction</h2>
      <p>I asked Gemini 3.5 Flash-Lite 200 growth questions, three times each. The questions stayed the same. Only the data from the tool changed.</p>
      <table>
        <caption>Answers with the wrong direction</caption>
        <thead>
          <tr><th scope="col">What the tool gave the AI</th><th scope="col">Newest numbers mislead</th><th scope="col">First numbers mislead</th></tr>
        </thead>
        <tbody>
          {REPLIES.map(([reply, label]) => (
            <tr key={reply}>
              <th scope="row">{label}</th>
              {[newest, first].map((group) => {
                const cell = of(group, reply, "false direction");
                return <td key={group}><b className={cell.count ? "some" : ""}>{cell.count}</b> of {cell.of}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <p>With the warning, the AI told the reader in all {warned} cases that the two numbers may not be comparable. It then gave the wrong direction in all {wrong.count}. It could have answered "cannot compare", and did not do so once.</p>
      <p>With both years from one report there was no wrong direction. This is expected, because the tool hands over the matching numbers. So the fix belongs in the tool, before the AI sees the data.</p>
      <details>
        <summary>How the test was done</summary>
        <p>The {wrong.of} and {of(first, "warning", "right").of} questions were chosen because mixing reports reverses the answer, so these counts are not how often it happens in daily use. In 60 easier questions, all three versions gave 60 correct answers. In 15 questions about companies or years that are not in the data, all three said so.</p>
        <p>The questions, the correct answers and the code were locked before the first question was asked. This is one AI model, asked once for each question and version. For the {wrong.count} of {wrong.of}, the 95% range is 94.9% to 100%.</p>
        <p>AI models labelled whether each answer warned the reader. Two separate passes agreed on {main["labellers agreed"].count} of {main["labellers agreed"].of}.</p>
        <p>The idea of a warning beside the newest numbers follows a public tool, <a href="https://github.com/cyanheads/secedgar-mcp-server">secedgar-mcp-server</a>. The wording and the tool tested here are my own.</p>
      </details>
    </section>
  );
}
