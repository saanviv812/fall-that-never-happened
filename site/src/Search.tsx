import { useMemo, useRef, useState } from "react";
import { Answers } from "./Answers";
import reasons from "../../results/reasons.json";
import names from "../../src/names.json";
import { month, report, year } from "./format";
import type { Company } from "./types";

const words = (s: string) => s.toLowerCase().replace(/&/g, " ").replace(/['’]s\b/g, "s").replace(/['’.]/g, "").split(/[^a-z0-9]+/).filter((w) => w && w !== "and");
/** "J.P. Morgan", "JPMorgan" and "jp morgan" are the same key */
const key = (s: string) => words(s).join("");
/** "International Business Machines Corp" is also found by "ibm" */
const initials = (s: string) => words(s).map((w) => w[0]).join("");
/** Everyday names and tickers, the same list that the agent uses */
const KNOWN = new Map(Object.entries(names).map(([name, id]) => [key(name), [id].flat()]));
const EXTRA = new Set("inc corp corporation company co ltd plc the revenue sales income net operating growth how much did do does was is what by in of for year grow grew fall fell rise change".split(" "));
/** "IBM Corp", "IBM revenue 2021" and "How much did IBM's sales grow in 2021?" are all read as "ibm" */
const bare = (s: string) => words(s.replace(/['’]s\b/g, "")).filter((w) => !EXTRA.has(w) && !/^(19|20)\d\d$/.test(w)).join("") || key(s);
/** Taken out only when nothing is found, because a company's name can have such words */
const MORE = new Set("should i buy sell shares share stock compared with than from to it its their has have a an profit about tell me show please why did not in or higher lower more less better worse".split(" "));
const barest = (s: string) => words(s.replace(/['’]s\b/g, "")).filter((w) => !EXTRA.has(w) && !MORE.has(w) && !/^\d+$/.test(w)).join("");

type Entry = { company: Company; key: string; bare: string; initials: string };
const entry = (c: Company): Entry => ({ company: c, key: key(c.name), bare: bare(c.name), initials: initials(c.name) });
const FILES = 64; // the same number as in src/site_data.py
type Year = [end: string, growth: number | null, filing: string];
const EXAMPLES = [["IBM", 51143], ["General Electric", 40545], ["Pfizer", 78003], ["Dollar Tree", 935703], ["RTX", 101829]] as const;

/** One report does not remove the effect of a business that was bought */
const BOUGHT: Record<string, string> = { "101829 2020-12-31 revenue": "Most of this rise is the merger with Raytheon. Without such changes, sales fell by $10.4 billion." };
const WHY: Record<string, string> = { "a business was sold, separated or closed": "a business was sold, separated or closed, and only one of the two mixed numbers includes it" };
const PLAIN: Record<string, string> = { revenue: "sales" };

export function Search({ start }: { start: Company }) {
  const [all, setAll] = useState<Entry[] | "failed" | null>(null);
  const [text, setText] = useState("");
  const [company, setCompany] = useState(start);
  const [at, setAt] = useState(0);
  const [years, setYears] = useState<Year[]>([]);
  const [plain, setPlain] = useState<string | null>(null); // a year end that is answered from the list of years
  const [unclear, setUnclear] = useState(false);
  const asked = useRef<Promise<Entry[]> | null>(null);
  const title = useRef<HTMLHeadingElement>(null);
  const list = useRef<HTMLUListElement>(null);
  const input = useRef<HTMLInputElement>(null);

  function load(): Promise<Entry[]> {
    if (!asked.current) {
      setAll(null);
      asked.current = fetch("./companies.json").then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then((list: Company[]) => list.map(entry));
      asked.current.then(setAll).catch(() => { asked.current = null; setAll("failed"); });
    }
    return asked.current;
  }

  function search(all: Entry[], typed: string): Entry[] {
    if (typed.length < 2) return [];
    const starts = all.filter((c) => c.key.startsWith(typed) || c.initials.startsWith(typed));
    const known = all.filter((c) => KNOWN.get(typed)?.includes(c.company.id));
    return [...new Set([...known, ...starts, ...all.filter((c) => c.key.includes(typed))])].slice(0, 6);
  }
  function match(all: Entry[]): Entry[] {
    const first = search(all, bare(text));
    return first.length ? first : search(all, barest(text));
  }
  const found = useMemo(() => (Array.isArray(all) ? match(all) : []), [text, all]);
  const nothing = Array.isArray(all) && text.trim().length > 1 && !found.length;

  async function choose(c: Company) {
    const wanted = text.match(/\b(19|20)\d\d\b/)?.[0];
    const list: Year[] = await fetch(`./growth/${c.id % FILES}.json`).then((r) => r.json()).then((f) => f[c.id] ?? []).catch(() => []);
    const reversed = wanted ? c.reversed.findIndex((r) => r.years[1].startsWith(wanted)) : c.reversed.length ? 0 : -1;
    setCompany(c); setYears(list); setAt(Math.max(reversed, 0)); setText(""); setUnclear(false);
    setPlain(reversed >= 0 ? null : list.find(([end]) => !wanted || end.startsWith(wanted))?.[0] ?? wanted ?? "");
    title.current?.focus();
    title.current?.scrollIntoView({ block: "nearest" });
  }
  /** Enter opens a company only when the name is clear. "United" can be six companies. */
  function enter(every: Entry[]) {
    const list = match(every), typed = [bare(text), barest(text)];
    const exact = list.filter((c) => typed.includes(c.bare) || typed.some((t) => KNOWN.get(t)?.length === 1 && KNOWN.get(t)![0] === c.company.id));
    const one = list.length === 1 ? list[0] : exact.length === 1 ? exact[0] : null;
    if (one) choose(one.company); else setUnclear(list.length > 1);
  }
  const example = (id: number) => load().then((every) => { const c = every.find((x) => x.company.id === id); if (c) choose(c.company); }, () => undefined);
  const move = (from: Element | null, step: 1 | -1) => ((step === 1 ? from?.nextElementSibling : from?.previousElementSibling)?.querySelector("button"))?.focus();
  const item = plain === null ? company.reversed[at] : undefined;
  const one = plain ? years.find(([end]) => end === plain) : undefined;
  const name = EXAMPLES.find(([, id]) => id === company.id)?.[0] ?? company.name;
  const why = item && reasons.find((r) => r.quote && r.id === company.id && item.measure === "revenue" && r.years[1] === item.years[1]);
  const bought = item && BOUGHT[`${company.id} ${item.years[1]} ${item.measure}`];
  const filings = item ? [...new Map([[item.mixedFrom[0], item.mixedFiled[0]], [item.mixedFrom[1], item.mixedFiled[1]], [item.sameFrom, item.sameFiled]])].sort((a, b) => a[1].localeCompare(b[1])) : [];

  return (
    <div className="search">
      <div className="finder">
        <label htmlFor="company" className="hidden">Company name</label>
        <input id="company" ref={input} type="search" placeholder="A company, or a question about one" maxLength={300} autoComplete="off" value={text} onFocus={load} onChange={(e) => { load(); setText(e.target.value); setUnclear(false); }}
          onKeyDown={(e) => {
            if (e.key === "Escape") setText("");
            if (e.key === "Enter") load().then(enter, () => undefined);
            if (e.key === "ArrowDown") { e.preventDefault(); list.current?.querySelector("button")?.focus(); }
          }} />
        <div role="status">
          {all === "failed" && <p>The company list did not load. <button className="again" onClick={load}>Load it again</button></p>}
          {all === null && text.length > 1 && <p>Loading the company list.</p>}
          {unclear && <p>More than one company matches. Pick one from the list.</p>}
          {nothing && <p>No match for this name. A part of the name also works, such as "micro" for Microsoft.</p>}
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
            {found.map(({ company: c }) => (
              <li key={c.id}><button onClick={() => choose(c)}>
                <span>{c.name}{found.some(({ company: o }) => o !== c && o.name === c.name) && `, SEC number ${c.id}`}</span>
                <span>{c.reversed.length ? `${c.reversed.length} wrong ${c.reversed.length === 1 ? "year" : "years"}` : "none wrong"}</span>
              </button></li>
            ))}
          </ul>
        )}
        <p className="examples">{EXAMPLES.map(([name, id]) => <button key={id} className="chip" aria-pressed={company.id === id} onClick={() => example(id)}>{name}</button>)}</p>
      </div>
      {!nothing && !unclear && <div className="card">
        <h3 ref={title} tabIndex={-1}>{item || one ? `Did ${name}'s ${item ? PLAIN[item.measure] ?? item.measure : "sales"} grow in ${(item?.years[1] ?? one![0]).slice(5, 7) === "12" ? "" : "the year to "}${year(item?.years[1] ?? one![0])}?` : name}</h3>
        {company.reversed.length > (item ? 1 : 0) && (
          <p className="chips" role="group" aria-label="Years that mixing reports gets wrong">
            {company.reversed.map((r, i) => <button key={i} className="chip" aria-pressed={!!item && i === at} onClick={() => { setAt(i); setPlain(null); }}>{year(r.years[1])} {PLAIN[r.measure] ?? r.measure}</button>)}
          </p>
        )}
        {item ? (
          <>
            <Answers key={`${item.sameFrom} ${item.years[1]} ${item.measure}`} item={item} />
            {why?.kind && <p>Why: {WHY[why.kind] ?? why.kind}.</p>}
            {bought && <p><b>{bought}</b></p>}
            <details>
              <summary>See the reports</summary>
              {why?.quote && <blockquote cite={why.url ?? undefined}>“{why.quote}”</blockquote>}
              <p>{why?.quote ? "This sentence is from the company's report. " : "A changed amount is usually normal accounting, for example after a business is sold. "}
                The reports: {filings.map(([filing, filed], i) => <span key={filing}>{i > 0 && ", "}<a href={report(company.id, filing)}>filed {month(filed)}</a></span>)}.</p>
              <p>I checked {company.checked} yearly comparisons for this company. The picture is for {year(item.years[0])} to {year(item.years[1])}.</p>
            </details>
          </>
        ) : one ? (
          <div className="reply">
            {one[1] === null ? <p>Two reports have both years and disagree on the direction, so no growth is shown here.</p> : <b>{one[1] === 0 ? "No change" : `${one[1] < 0 ? "Down" : "Up"} ${Math.abs(one[1])}%`}</b>}
            <p>Both years are from <a href={report(company.id, one[2])}>one report</a>.{one[1] !== null && " Mixing reports does not change the direction here."}</p>
          </div>
        ) : <p>{plain ? `There is no sales growth for ${plain} in the data for this company.` : "There is no yearly sales growth in the data for this company."}</p>}
        {plain !== null && years.length > 1 && (
          <p className="chips" role="group" aria-label="Other years">
            {years.slice(0, 8).map(([end]) => <button key={end} className="chip" aria-pressed={end === plain} onClick={() => { const i = company.reversed.findIndex((r) => r.measure === "revenue" && r.years[1] === end); setAt(Math.max(i, 0)); setPlain(i < 0 ? end : null); }}>{year(end)}</button>)}
          </p>
        )}
      </div>}
    </div>
  );
}
