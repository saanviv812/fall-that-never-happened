import reasons from "../../results/reasons.json";
import { change, money, month, report, year } from "./format";
import type { Reversal } from "./types";

/** One report does not remove the effect of a business that was bought */
const BOUGHT: Record<string, string> = { "101829 2020-12-31 revenue": "Most of the rise inside one report is the merger with Raytheon. Without such changes, sales fell by $10.4 billion." };

type Props = { company: number; name: string; item: Reversal; part?: string; one: boolean; onSwitch: (one: boolean) => void };

/** Two columns. The part that differs between the two reports is marked, then breaks away or fills in. */
export function Compare({ company, name, item, part, one, onSwitch }: Props) {
  const values = one ? item.same : item.mixed;
  const from = one ? [item.sameFrom, item.sameFrom] : item.mixedFrom;
  const filed = one ? [item.sameFiled, item.sameFiled] : item.mixedFiled;
  const all = [...item.mixed, ...item.same];
  const top = Math.max(...all, 0);
  const low = Math.min(...all, 0);
  const pct = (v: number) => ((v - low) / (top - low)) * 100;
  const box = (a: number, b: number) => ({ bottom: `${pct(Math.min(a, b))}%`, height: `${pct(Math.max(a, b)) - pct(Math.min(a, b))}%` });
  const line = (v: [number, number]) => ({ x1: 0, y1: 100 - pct(v[0]), x2: 100, y2: 100 - pct(v[1]) });
  const why = reasons.find((r) => r.quote && r.id === company && item.measure === "revenue" && r.years[1] === item.years[1]);
  // 7 pairs look the same after rounding, so they are written in full
  const both = (a: number, b: number) => (money(a) === money(b) ? [a, b].map((v) => `$${v.toLocaleString("en-US")}`) : [money(a), money(b)]);
  const changed = [0, 1].filter((i) => item.mixed[i] !== item.same[i]).map((i) => { const [right, other] = both(item.same[i], item.mixed[i]); return `${year(item.years[i])} as ${right}, not ${other}`; });

  const bought = BOUGHT[`${company} ${item.years[1]} ${item.measure}`];

  return (
    <figure className="compare" data-one={one}>
      <div className="switch" role="group" aria-label="Which numbers to compare">
        <button aria-pressed={!one} onClick={() => onSwitch(false)}>Two reports mixed</button>
        <button aria-pressed={one} onClick={() => onSwitch(true)}>Both years from one report</button>
      </div>
      <p className="what">{name} {item.measure}, {year(item.years[0])} to {year(item.years[1])}</p>
      <div aria-live="polite">
        <p className="growth">{change(values)}</p>
        <p className="other">{one ? `With two reports mixed: ${change(item.mixed).toLowerCase()}, the wrong direction` : `Wrong direction. Inside one report: ${change(item.same).toLowerCase()}`}</p>
      </div>
      <div className="stage" aria-hidden="true">
        {[0, 1].map((i) => {
          const [mixed, same] = [item.mixed[i], item.same[i]];
          const solid = mixed * same > 0 ? (Math.abs(mixed) < Math.abs(same) ? mixed : same) : 0;
          const extra = Math.abs(mixed) > Math.abs(same);
          const room = Math.abs(pct(mixed) - pct(same)) > 17 && mixed * same > 0;
          const amount = money(Math.abs(mixed - same));
          return (
            <div className="column" key={i}>
              <div className="solid" style={box(0, solid)} />
              {mixed !== solid && <div className={extra ? "part mixed off" : "part mixed"} style={box(solid, mixed)}>{extra && room && <span>{part ? `${part}, ${amount}` : one ? `${amount}, left out` : `${amount}, in this number only`}</span>}</div>}
              {same !== solid && <div className="part same" style={box(solid, same)}>{room && <span>{amount} missing</span>}</div>}
            </div>
          );
        })}
        <div className="zero" style={{ bottom: `${pct(0)}%` }}>{low < 0 && <span>0</span>}</div>
        <svg className="slope" viewBox="0 0 100 100" preserveAspectRatio="none">
          <line className="of-mixed" {...line(item.mixed)} />
          <line className="of-same" {...line(item.same)} />
        </svg>
      </div>
      <p className="key">
        {[0, 1].some((i) => Math.abs(item.mixed[i]) > Math.abs(item.same[i]) || item.mixed[i] * item.same[i] < 0) && <span className="mixed">{one ? "Not in this report" : "Not in the report with both years"}</span>}
        {!one && [0, 1].some((i) => Math.abs(item.mixed[i]) < Math.abs(item.same[i]) || item.mixed[i] * item.same[i] < 0) && <span className="same">Missing from the mixed number</span>}
      </p>
      <div className="labels">
        {[0, 1].map((i) => (
          <p key={i}>
            <span>{year(item.years[i])}</span>
            <b>{money(values[i])}</b>
            <a href={report(company, from[i])}>Report filed {month(filed[i])}</a>
          </p>
        ))}
      </div>
      <figcaption>
        {one ? `The report filed in ${month(item.sameFiled)} has both years.` : `The report with both years, filed in ${month(item.sameFiled)}, shows ${changed.join(", and ")}.`}
        {bought && <b className="bought">{bought}</b>}
      </figcaption>
      {one && why?.quote && (
        <blockquote cite={why.url ?? undefined}>
          <p>“{why.quote}”</p>
          <p><a href={why.url ?? ""}>{why.partly ? "The main reason" : "The reason"} {year(item.years[0])} changed, from this report</a></p>
        </blockquote>
      )}
    </figure>
  );
}
