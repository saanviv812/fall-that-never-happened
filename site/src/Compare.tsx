import { useState } from "react";
import reasons from "../../results/reasons.json";
import { change, money, month, report, year } from "./format";
import type { Reversal } from "./types";

/** Two columns. The part that differs between the two reports breaks away from the column. */
export function Compare({ company, name, item }: { company: number; name: string; item: Reversal }) {
  const [one, setOne] = useState(false);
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
  const gap = item.same[0] - item.mixed[0];

  return (
    <figure className="compare" data-one={one}>
      <div className="switch" role="group" aria-label="Which numbers to compare">
        <button aria-pressed={!one} onClick={() => setOne(false)}>Two reports mixed</button>
        <button aria-pressed={one} onClick={() => setOne(true)}>Both years from one report</button>
      </div>
      <p className="what">{name} {item.measure}, {year(item.years[0])} to {year(item.years[1])}</p>
      <p className="growth" aria-live="polite">{change(values)}</p>
      <div className="stage" aria-hidden="true">
        {[0, 1].map((i) => {
          const [mixed, same] = [item.mixed[i], item.same[i]];
          const solid = mixed * same > 0 ? (Math.abs(mixed) < Math.abs(same) ? mixed : same) : 0;
          const tall = i === 0 && mixed > same && same > 0 && pct(mixed) - pct(same) > 16;
          return (
            <div className="column" key={i}>
              <div className="solid" style={box(0, solid)} />
              {mixed !== solid && <div className="part mixed" style={box(solid, mixed)}>
                {tall && <span>{money(Math.abs(mixed - same))}, older number only</span>}
              </div>}
              {same !== solid && <div className="part same" style={box(solid, same)} />}
            </div>
          );
        })}
        <svg className="slope" viewBox="0 0 100 100" preserveAspectRatio="none">
          <line className="of-mixed" {...line(item.mixed)} />
          <line className="of-same" {...line(item.same)} />
        </svg>
      </div>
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
        {one
          ? `The report filed in ${month(item.sameFiled)} has both years${gap ? `, and shows ${year(item.years[0])} as ${money(item.same[0])}` : ""}.`
          : "The two numbers come from different reports."}
      </figcaption>
      {one && why?.quote && (
        <blockquote cite={why.url}>
          <p>“{why.quote}”</p>
          <p><a href={why.url}>{why.partly ? "The main reason" : "The reason"} {year(item.years[0])} changed, from this report</a></p>
        </blockquote>
      )}
    </figure>
  );
}
