import { useMemo, useRef, useState } from "react";
import { Compare } from "./Compare";
import names from "../../src/names.json";
import { change, year } from "./format";
import type { Company } from "./types";

const words = (s: string) => s.toLowerCase().replace(/&/g, " ").replace(/['’.]/g, "").split(/[^a-z0-9]+/).filter((w) => w && w !== "and");
/** "J.P. Morgan", "JPMorgan" and "jp morgan" are the same key */
const key = (s: string) => words(s).join("");
/** "International Business Machines Corp" is also found by "ibm" */
const initials = (s: string) => words(s).map((w) => w[0]).join("");
/** Everyday names and tickers, the same list that the agent uses */
const KNOWN = new Map(Object.entries(names).map(([name, id]) => [key(name), [id].flat()]));
const EXTRA = new Set("inc corp corporation company co ltd plc the revenue sales income net operating growth".split(" "));
/** "IBM Corp" and "IBM revenue 2021" are both read as "ibm" */
const bare = (s: string) => words(s).filter((w) => !EXTRA.has(w) && !/^(19|20)\d\d$/.test(w)).join("") || key(s);
const EXAMPLES = [["IBM", 51143], ["General Electric", 40545], ["Pfizer", 78003], ["Dollar Tree", 935703], ["AIG", 5272], ["RTX", 101829]] as const;

export function Search({ start }: { start: Company }) {
  const [all, setAll] = useState<Company[] | "failed" | null>(null);
  const [text, setText] = useState("");
  const [company, setCompany] = useState(start);
  const [at, setAt] = useState(0);
  const [one, setOne] = useState(false);
  const asked = useRef<Promise<Company[]> | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const list = useRef<HTMLUListElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const drawing = useRef<HTMLDivElement>(null);

  function load(): Promise<Company[]> {
    if (!asked.current) {
      setAll(null);
      asked.current = fetch("./companies.json").then((r) => (r.ok ? r.json() : Promise.reject(r.status)));
      asked.current.then(setAll).catch(() => { asked.current = null; setAll("failed"); });
    }
    return asked.current;
  }

  function match(all: Company[]): Company[] {
    const typed = bare(text);
    if (typed.length < 2) return [];
    const starts = all.filter((c) => key(c.name).startsWith(typed) || initials(c.name).startsWith(typed));
    const known = all.filter((c) => KNOWN.get(typed)?.includes(c.id));
    return [...new Set([...known, ...starts, ...all.filter((c) => !starts.includes(c) && key(c.name).includes(typed))])].slice(0, 6);
  }
  const found = useMemo(() => (Array.isArray(all) ? match(all) : []), [text, all]);

  function choose(c: Company) {
    setCompany(c); setAt(0); setText("");
    title.current?.focus();
    title.current?.scrollIntoView({ block: "nearest" });
  }
  const example = (id: number) => load().then((every) => { const c = every.find((x) => x.id === id); if (c) choose(c); }, () => undefined);
  const move = (from: Element | null, step: 1 | -1) => ((step === 1 ? from?.nextElementSibling : from?.previousElementSibling)?.querySelector("button"))?.focus();
  function pick(i: number) {
    setAt(i);
    // on a phone the drawing is below the list, so it is brought into view
    if (window.matchMedia("(max-width: 860px)").matches) requestAnimationFrame(() => drawing.current?.scrollIntoView({ block: "start" }));
  }
  const item = company.reversed[at];
  const times = company.checked === 1 ? "yearly comparison" : "yearly comparisons";

  return (
    <div className="search">
      <div className="finder">
        <label htmlFor="company">Company name</label>
        <input id="company" ref={input} type="search" autoComplete="off" value={text} onFocus={load} onChange={(e) => { load(); setText(e.target.value); }}
          onKeyDown={(e) => {
            if (e.key === "Escape") setText("");
            if (e.key === "Enter") load().then((every) => { const first = match(every)[0]; if (first) choose(first); }, () => undefined);
            if (e.key === "ArrowDown") { e.preventDefault(); list.current?.querySelector("button")?.focus(); }
          }} />
        <div role="status">
          {all === "failed" && <p>The company list did not load. <button className="again" onClick={load}>Load it again</button></p>}
          {all === null && text.length > 1 && <p>Loading the company list.</p>}
          {Array.isArray(all) && text.trim().length > 1 && !found.length && <p>No match for this name. A part of the name also works, such as "micro" for Microsoft.</p>}
        </div>
        {found.length > 0 && (
          <ul className="results" ref={list} onKeyDown={(e) => {
            if (e.key === "Escape") { setText(""); input.current?.focus(); }
            if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
            e.preventDefault();
            const row = (e.target as Element).closest("li");
            if (e.key === "ArrowUp" && !row?.previousElementSibling) input.current?.focus();
            else move(row, e.key === "ArrowDown" ? 1 : -1);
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
            ? `Taking the first or the newest number for each year reverses the direction in ${company.reversed.length} of ${company.checked} ${times}.`
            : `Mixing reports does not reverse the direction in ${company.checked === 1 ? "the one yearly comparison" : `any of the ${company.checked} yearly comparisons`} I checked.`}
        </p>
        {company.reversed.length > 1 && (
          <>
            <p className="head"><span>Year and measure</span><span>Inside one report</span></p>
            <ul className="years">
              {company.reversed.map((r, i) => (
                <li key={i}><button aria-pressed={i === at} onClick={() => pick(i)}><span>{year(r.years[1])}, {r.measure}</span><span>{change(r.same)}</span></button></li>
              ))}
            </ul>
          </>
        )}
      </div>
      <div ref={drawing}>{item && <Compare company={company.id} name={company.name} item={item} one={one} onSwitch={setOne} />}</div>
    </div>
  );
}
