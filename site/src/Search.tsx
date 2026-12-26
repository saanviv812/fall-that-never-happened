import { useMemo, useRef, useState } from "react";
import { Compare } from "./Compare";
import { change, year } from "./format";
import type { Company } from "./types";

const plain = (s: string) => s.toLowerCase().replace(/[^a-z0-9 ]/g, "");
/** "International Business Machines Corp" is also found by "ibm" */
const initials = (s: string) => plain(s).split(" ").map((w) => w[0]).join("");

export function Search({ start }: { start: Company }) {
  const [all, setAll] = useState<Company[] | "failed" | null>(null);
  const [text, setText] = useState("");
  const [company, setCompany] = useState(start);
  const [at, setAt] = useState(0);
  const asked = useRef(false);

  function load() {
    if (asked.current) return;
    asked.current = true;
    fetch("./companies.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setAll)
      .catch(() => { asked.current = false; setAll("failed"); });
  }

  const found = useMemo(() => {
    const key = plain(text).trim();
    if (key.length < 2 || !Array.isArray(all)) return [];
    const starts = all.filter((c) => plain(c.name).startsWith(key) || (key.length > 1 && initials(c.name).startsWith(key)));
    return [...starts, ...all.filter((c) => !starts.includes(c) && plain(c.name).includes(key))].slice(0, 6);
  }, [text, all]);

  function choose(c: Company) { setCompany(c); setAt(0); setText(""); }
  const item = company.reversed[at];

  return (
    <div className="search">
      <div className="finder">
        <label htmlFor="company">Company name</label>
        <input id="company" type="search" autoComplete="off" value={text} onFocus={load} onChange={(e) => { load(); setText(e.target.value); }} />
        <div role="status">
          {all === "failed" && <p>The company list did not load. Check the connection and click the box again.</p>}
          {all === null && text.length > 1 && <p>Loading the company list.</p>}
          {Array.isArray(all) && text.trim().length > 1 && !found.length && <p>No company with this name. US companies that file yearly reports are included.</p>}
        </div>
        {found.length > 0 && (
          <ul className="results">
            {found.map((c) => <li key={c.id}><button onClick={() => choose(c)}><span>{c.name}</span><span>{c.reversed.length} of {c.checked} reversed</span></button></li>)}
          </ul>
        )}
        <h3>{company.name}</h3>
        <p>
          {company.reversed.length
            ? `In ${company.reversed.length} of ${company.checked} yearly comparisons, mixing two reports reverses the direction.`
            : `All ${company.checked} yearly comparisons keep the same direction, even when reports are mixed.`}
        </p>
        {company.reversed.length > 1 && (
          <ul className="years">
            {company.reversed.map((r, i) => (
              <li key={i}><button aria-pressed={i === at} onClick={() => setAt(i)}><span>{year(r.years[1])}, {r.measure}</span><span>{change(r.same)}</span></button></li>
            ))}
          </ul>
        )}
      </div>
      {item ? <Compare key={`${company.id}-${at}`} company={company.id} name={company.name} item={item} /> : <div className="nothing" />}
    </div>
  );
}
