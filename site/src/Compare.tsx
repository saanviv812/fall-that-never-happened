import reasons from "../../results/reasons.json";
import { change, money, month, report, year } from "./format";
import type { Reversal } from "./types";

/** One report does not remove the effect of a business that was bought */
const BOUGHT: Record<string, string> = { "101829 2020-12-31 revenue": "Most of the rise inside one report is the merger with Raytheon. Without such changes, sales fell by $10.4 billion." };

type Paper = { filing: string; filed: string; values: [number?, number?] };
type Props = { company: number; name: string; item: Reversal; notes?: Record<string, string>; one: boolean; onSwitch: (one: boolean) => void };

/** The report a mixed number is shown on. If the report with both years prints the same number, no third report is needed. */
const source = (item: Reversal, i: number) => (item.mixed[i] === item.same[i] ? item.sameFrom : item.mixedFrom[i]);

/** The reports that the numbers come from, oldest first */
function papers(item: Reversal): Paper[] {
  const all = new Map<string, Paper>();
  const add = (filing: string, filed: string, i: number, value: number) => {
    const paper = all.get(filing) ?? { filing, filed, values: [] };
    paper.values[i] = value;
    all.set(filing, paper);
  };
  [0, 1].forEach((i) => { if (source(item, i) !== item.sameFrom) add(item.mixedFrom[i], item.mixedFiled[i], i, item.mixed[i]); add(item.sameFrom, item.sameFiled, i, item.same[i]); });
  return [...all.values()].sort((a, b) => a.filed.localeCompare(b.filed));
}

/** The company's own reports side by side. The same year is on the same line, and a highlighter marks the numbers used. */
export function Compare({ company, name, item, notes, one, onSwitch }: Props) {
  const why = reasons.find((r) => r.quote && r.id === company && item.measure === "revenue" && r.years[1] === item.years[1]);
  const bought = BOUGHT[`${company} ${item.years[1]} ${item.measure}`];
  // 7 pairs look the same after rounding, so they are written in full
  const alike = [0, 1].some((i) => item.mixed[i] !== item.same[i] && money(item.mixed[i]) === money(item.same[i]));
  const amount = (v: number) => (alike ? `$${v.toLocaleString("en-US")}` : money(v));
  const used = (paper: Paper, i: number) => (one ? paper.filing === item.sameFrom : paper.filing === source(item, i));
  const sheets = papers(item);

  return (
    <figure className="compare">
      <div className="papers" data-count={sheets.length}>
        {sheets.map((paper) => (
          <div className="paper" key={paper.filing}>
            <p className="cover"><b>{name}</b><span>Annual report</span><a href={report(company, paper.filing)}>Filed {month(paper.filed)}</a></p>
            <table>
              <caption>{item.measure}</caption>
              <tbody>
                {[0, 1].map((i) => {
                  const value = paper.values[i];
                  return (
                    <tr key={i}>
                      <th scope="row">{year(item.years[i])}</th>
                      <td>
                        {value === undefined
                          ? <span className="empty">{paper.filed < item.years[1] && i === 1 ? "year not over yet" : "not used here"}</span>
                          : <b className={used(paper, i) ? "used" : ""}>{amount(value)}</b>}
                        {value !== undefined && notes?.[`${paper.filing} ${i}`] && <small>{notes[`${paper.filing} ${i}`]}</small>}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ))}
      </div>
      <div className="answers" role="group" aria-label="Which numbers to compare">
        <button className="wrong" aria-pressed={!one} onClick={() => onSwitch(false)}>
          <span>One number from each report</span><b>{change(item.mixed)}</b><em>Wrong direction</em>
        </button>
        <button className="right" aria-pressed={one} onClick={() => onSwitch(true)}>
          <span>Both numbers from one report</span><b>{change(item.same)}</b><em>Right direction</em>
        </button>
      </div>
      {bought && <figcaption><b>{bought}</b></figcaption>}
      {!notes && why?.quote && (
        <blockquote cite={why.url ?? undefined}>
          <p>“{why.quote}”</p>
          <p><a href={why.url ?? ""}>{why.partly ? "The main reason" : "The reason"} {year(item.years[0])} changed, from the report filed in {month(item.sameFiled)}</a></p>
        </blockquote>
      )}
    </figure>
  );
}
