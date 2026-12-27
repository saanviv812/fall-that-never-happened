import { useMemo, useRef, useState } from "react";
import { Compare } from "./Compare";
import { change, year } from "./format";
import type { Company } from "./types";

const words = (s: string) => s.toLowerCase().replace(/&/g, " ").replace(/['’.]/g, "").split(/[^a-z0-9]+/).filter((w) => w && w !== "and");
/** "J.P. Morgan", "JPMorgan" and "jp morgan" are the same key */
const key = (s: string) => words(s).join("");
/** "International Business Machines Corp" is also found by "ibm" */
const initials = (s: string) => words(s).map((w) => w[0]).join("");
const FORMER: Record<string, string> = { facebook: "meta", google: "alphabet", raytheon: "rtx", dupont: "eidp" };
const EXAMPLES = [["IBM", 51143], ["General Electric", 40545], ["Pfizer", 78003], ["Dollar Tree", 935703], ["AIG", 5272]] as const;

export function Search({ start }: { start: Company }) {
  const [all, setAll] = useState<Company[] | "failed" | null>(null);
  const [text, setText] = useState("");
  const [company, setCompany] = useState(start);
  const [at, setAt] = useState(0);
  const [one, setOne] = useState(false);
  const asked = useRef<Promise<Company[]> | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const list = useRef<HTMLUListElement>(null);

  function load(): Promise<Company[]> {
    if (!asked.current) {
      setAll(null);
      asked.current = fetch("./companies.json").then((r) => (r.ok ? r.json() : Promise.reject(r.status)));
      asked.current.then(setAll).catch(() => { asked.current = null; setAll("failed"); });
    }
    return asked.current;
  }

  const found = useMemo(() => {
    const typed = key(text);
    if (typed.length < 2 || !Array.isArray(all)) return [];
    const starts = all.filter((c) => key(c.name).startsWith(typed) || initials(c.name).startsWith(typed) || (FORMER[typed] && key(c.name).startsWith(FORMER[typed])));
    return [...starts, ...all.filter((c) => !starts.includes(c) && key(c.name).includes(typed))].slice(0, 6);
  }, [text, all]);

  function choose(c: Company) {
    setCompany(c); setAt(0); setText("");
    title.current?.focus();
  }
  const example = (id: number) => load().then((every) => { const c = every.find((x) => x.id === id); if (c) choose(c); }, () => undefined);
  const move = (from: Element | null, step: 1 | -1) => ((step === 1 ? from?.nextElementSibling : from?.previousElementSibling)?.querySelector("button"))?.focus();
  const item = company.reversed[at];
  const times = company.checked === 1 ? "yearly comparison" : "yearly comparisons";

  return (
    <div className="search">
      <div className="finder">
        <label htmlFor="company">Company name</label>
        <input id="company" type="search" autoComplete="off" value={text} onFocus={load} onChange={(e) => { load(); setText(e.target.value); }}
          onKeyDown={(e) => {
            if (e.key === "Enter" && found[0]) choose(found[0]);
            if (e.key === "ArrowDown") { e.preventDefault(); list.current?.querySelector("button")?.focus(); }
          }} />
        <div role="status">
          {all === "failed" && <p>The company list did not load. <button className="again" onClick={load}>Load it again</button></p>}
          {all === null && text.length > 1 && <p>Loading the company list.</p>}
          {Array.isArray(all) && key(text).length > 1 && !found.length && <p>No company with this name in the data. It may have reported under another name.</p>}
        </div>
        {found.length > 0 && (
          <ul className="results" ref={list} onKeyDown={(e) => {
            if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
            e.preventDefault(); move((e.target as Element).closest("li"), e.key === "ArrowDown" ? 1 : -1);
          }}>
            {found.map((c) => (
              <li key={c.id}><button onClick={() => choose(c)}>
                <span>{c.name}{found.some((o) => o !== c && o.name === c.name) && `, SEC number ${c.id}`}</span>
                <span>{c.reversed.length} of {c.checked} reversed</span>
              </button></li>
            ))}
          </ul>
        )}
        <p className="examples">{EXAMPLES.map(([name, id]) => <button key={id} onClick={() => example(id)}>{name}</button>)}</p>
        <h3 ref={title} tabIndex={-1}>{company.name}</h3>
        <p>
          {company.reversed.length
            ? `Mixing two reports reverses the direction in ${company.reversed.length} of ${company.checked} ${times}.`
            : `Mixing reports does not reverse the direction in ${company.checked === 1 ? "the one yearly comparison" : `any of the ${company.checked} yearly comparisons`} I checked.`}
        </p>
        {company.reversed.length > 1 && (
          <>
            <p className="head"><span>Year and measure</span><span>Inside one report</span></p>
            <ul className="years">
              {company.reversed.map((r, i) => (
                <li key={i}><button aria-pressed={i === at} onClick={() => setAt(i)}><span>{year(r.years[1])}, {r.measure}</span><span>{change(r.same)}</span></button></li>
              ))}
            </ul>
          </>
        )}
      </div>
      {item && <Compare key={`${company.id}-${at}`} company={company.id} name={company.name} item={item} one={one} onSwitch={setOne} />}
    </div>
  );
}
