import { Bar, BarChart, LabelList, ReferenceLine, XAxis, YAxis } from "recharts";
import { money, year } from "./format";
import type { Reversal } from "./types";

const short = (v: number) => money(v).replace(" billion", "B").replace(" million", "M");

type LabelProps = { x?: number | string; y?: number | string; width?: number | string; height?: number | string; index?: number };
/** Name and amount inside a bar */
const inside = (name: string, amounts: (string | undefined)[], color: string) => (p: LabelProps) => {
  const amount = amounts[p.index ?? 0];
  if (!amount) return <g />;
  const narrow = Number(p.width) < 110, x = Number(p.x) + (narrow ? 8 : 14), middle = Number(p.y) + Number(p.height) / 2;
  return <text x={x} fill={color} fontSize={narrow ? 14 : 16}><tspan x={x} y={middle - 5} fontWeight={600}>{name}</tspan><tspan x={x} y={middle + 17}>{amount}</tspan></text>;
};

/** What is inside each year's number. The two IBM parts can be compared, the two full bars cannot. */
export function Parts({ item }: { item: Reversal }) {
  const [before, now] = item.same, left = item.mixed[0] - before;
  const rows = [{ year: "2020", ibm: before, left }, { year: "2021", ibm: now, left: undefined }];
  return (
    <BarChart responsive data={rows} layout="vertical" className="chart" style={{ height: 232 }} margin={{ top: 0, right: 0, bottom: 0, left: 0 }} barCategoryGap={12}>
      <XAxis type="number" hide domain={[0, item.mixed[0]]} />
      <YAxis type="category" dataKey="year" axisLine={false} tickLine={false} width={52} tick={{ fill: "var(--ink)", fontSize: 17, fontWeight: 600 }} />
      <Bar dataKey="ibm" stackId="a" fill="var(--ibm)" radius={[8, 0, 0, 8]}><LabelList content={inside("IBM", [short(before), short(now)], "#fff")} /></Bar>
      <Bar dataKey="left" stackId="a" fill="var(--sold)" radius={[0, 8, 8, 0]}><LabelList content={inside("Kyndryl", [short(left), undefined], "var(--ink)")} /></Bar>
    </BarChart>
  );
}

/** Two years as two bars. Both pictures of a case share one scale. */
export function Pair({ item, values, kind }: { item: Reversal; values: [number, number]; kind: "wrong" | "right" }) {
  const all = [...item.mixed, ...item.same, 0];
  const rows = values.map((v, i) => ({ year: year(item.years[i]).replace(/^([A-Z][a-z]{2})[a-z]+ /, "$1 "), value: v, label: short(v) }));
  return (
    <BarChart responsive data={rows} className="chart" style={{ height: 210 }} margin={{ top: 26, right: 0, bottom: 0, left: 0 }} barCategoryGap="18%">
      <XAxis dataKey="year" axisLine={false} tickLine={false} tick={{ fill: "var(--ink)", fontSize: 14 }} tickMargin={Math.min(...all) < 0 ? 22 : 8} interval={0} />
      <YAxis hide domain={[Math.min(...all), Math.max(...all)]} />
      <ReferenceLine y={0} stroke="var(--ink-3)" />
      <Bar dataKey="value" fill={kind === "wrong" ? "var(--wrong)" : "var(--right)"} radius={6}><LabelList dataKey="label" position="top" fill="var(--ink)" fontSize={15} fontWeight={600} /></Bar>
    </BarChart>
  );
}

/** 100 companies, with the affected ones marked */
export function Hundred({ hits }: { hits: number }) {
  return (
    <svg className="hundred" viewBox="0 0 396 96" role="img" aria-label={`${hits} of 100 companies`}>
      {Array.from({ length: 100 }, (_, i) => <rect key={i} className={i < hits ? "hit" : ""} x={Math.floor(i / 5) * 20} y={(i % 5) * 20} width="16" height="16" rx="4" />)}
    </svg>
  );
}

export type Result = { name: string; count: number; of: number };
/** Wrong answers out of all the questions */
export function WrongAnswers({ rows }: { rows: Result[] }) {
  const data = rows.map((r) => ({ ...r, right: r.of - r.count, label: `${r.count} of ${r.of} wrong` }));
  return (
    <div className="bars">
      {data.map((row) => (
        <div key={row.name}>
          <p><span>{row.name}</span><b>{row.label}</b></p>
          <BarChart responsive accessibilityLayer={false} data={[row]} layout="vertical" className="track" style={{ height: 28 }} margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
            <XAxis type="number" hide domain={[0, row.of]} />
            <YAxis type="category" dataKey="name" hide />
            <Bar dataKey="count" fill="var(--wrong)" barSize={28} radius={6} />
          </BarChart>
        </div>
      ))}
    </div>
  );
}
