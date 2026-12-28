import main from "../../results/main.json";
import sentences from "../../results/sentences.json";
import warnings from "../../results/warnings.json";
import pfizer from "./examples/pfizer.json";
import { WrongAnswers } from "./charts";
import { change } from "./format";
import type { Company } from "./types";

type Count = { count: number; of: number; low: number; high: number };
const groups = main.groups as unknown as Record<string, Record<string, Record<string, Count>>>;
const REPLIES: [string, string][] = [
  ["warning", "One number for each year, with a warning"],
  ["all_versions", "Every number, each with its report"],
  ["matched_pair", "Both years from one report"],
];
const [newest, first] = ["latest rule misleads", "first rule misleads"];
const appeared = warnings.answered;
const percent = (v: number) => v > 0 && v < 0.0005 ? "under 0.1%" : `${(v * 100).toFixed(1).replace(".0", "")}%`;
const example = (pfizer as unknown as Company).reversed.find((r) => r.measure === "revenue" && r.years[1] === "2018-12-31")!;

export function AiTest() {
  const wrong = groups[newest].warning["false direction"];
  return (
    <section className="tile dark" id="test">
      <h2>Does it help to warn the AI?</h2>
      <p className="lead">No. The AI passed the warning on to the reader, and gave the wrong growth anyway.</p>
      <WrongAnswers rows={REPLIES.map(([reply, name]) => ({ name, count: groups[newest][reply]["false direction"].count, of: groups[newest][reply]["false direction"].of }))} />
      <p className="note">{wrong.of} growth questions where mixing reports gives the wrong answer, asked with three versions of a data tool. The AI model is Gemini 3.5 Flash-Lite. The last version is expected to be 0, because it hands over the matching numbers.</p>
      <details>
        <summary>How the test was done</summary>
        <div className="wide"><table>
          <caption>Wrong direction, with the 95% range</caption>
          <thead><tr><th scope="col">What the tool gave the AI</th><th scope="col">Newest numbers mislead, like Pfizer 2018</th><th scope="col">First numbers mislead, like IBM 2021</th></tr></thead>
          <tbody>
            {REPLIES.map(([reply, label]) => (
              <tr key={reply}><th scope="row">{label}</th>{[newest, first].map((group) => {
                const cell = groups[group][reply]["false direction"];
                return <td key={group}>{cell.count} of {cell.of}<small>{percent(cell.low)} to {percent(cell.high)}</small></td>;
              })}</tr>
            ))}
          </tbody>
        </table></div>
        <p>I chose these {wrong.of} and 40 questions because mixing reports reverses the answer, so they do not show how often this happens in daily use.</p>
        <p>I gave Gemini 3.5 Flash-Lite the same 200 growth questions with three versions of a data tool. The first version gives the newest number for each year. If no single report has those two numbers together, it adds a warning that they may not be comparable.</p>
        <p>The AI copied the warning into its note for the reader each time. My instructions asked for such a note, so the copying is expected. The choice to answer was its own.</p>
        <p>In {wrong.count} of the {appeared} questions the two numbers point the wrong way, so the growth from the answer was wrong too. Pfizer's 2018 revenue is one: {change(example.mixed).toLowerCase()} from the newest numbers, {change(example.same).toLowerCase()} inside one report. In the IBM type of question the newest numbers are already right, so 0 of 40 is expected there.</p>
        <p>For a team that builds such a tool, my suggestion is to return both years from one report. Giving every reported number also did well: this model was wrong in 1 of 70 and 2 of 40. I did not test clearer instructions or a stronger model. The agent on this page has extra checks that were added after this test, so they are not part of the result.</p>
        <p>All three versions answered 60 of 60 easier questions correctly, and said that the data was missing in 15 of 15 questions about companies or years that are not there. With every number given, the AI said "cannot compare" in 2 of the 40.</p>
        <p>A reader who always follows the warning would get 0 of {wrong.of} wrong, but would also leave 30 easier questions unanswered. A reader who never follows it would get all {wrong.of} wrong. The AI did the second.</p>
        <p>In {sentences["false direction in words"]} of the {sentences.answers} answers, the sentence for the reader said "up" or "down" in words. The other {sentences["two amounts, no direction in words"]} gave the two amounts beside the warning.</p>
        <p>In an earlier test with 30 other questions, each asked twice, the same model saw one report at a time and gave no wrong direction in 60 answers. When it saw every number, 3 of 60 were wrong.</p>
        <p>For 15 questions about years that are three years apart, no single report has both. The AI answered all 15 with each version. It warned the reader in 15, 1 and 15 of them, in the order of the table.</p>
        <p>The questions, the correct answers and the code were locked before the first question was asked. Each question was asked once for each version. AI models labelled the warnings and the sentences. Two separate passes agreed on {main["labellers agreed"].count} of {main["labellers agreed"].of} and {sentences["labellers agreed"]} of {sentences.answers}. The sentences were labelled after the score.</p>
      </details>
    </section>
  );
}
