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

/** The year and its total, written above the bar */
const above = (totals: string[]) => (p: LabelProps) => {
  const i = p.index ?? 0;
  return <text x={Number(p.x)} y={Number(p.y) - 12} fill="var(--ink)" fontSize={17}><tspan fontWeight={600}>{["2020", "2021"][i]}</tspan><tspan dx={10}>{totals[i]}</tspan></text>;
};

/** What is inside each year's number. When the part that left is taken out, only its outline stays. */
export function Parts({ item, out }: { item: Reversal; out: boolean }) {
  const [before, now] = item.same, left = item.mixed[0] - before;
  const rows = [{ year: "2020", ibm: before, left }, { year: "2021", ibm: now, left: undefined }];
  return (
    <BarChart responsive accessibilityLayer={false} data={rows} layout="vertical" className="chart" style={{ height: 244 }} margin={{ top: 34, right: 1, bottom: 0, left: 0 }} barCategoryGap={0}>
      <XAxis type="number" hide domain={[0, item.mixed[0]]} />
      <YAxis type="category" dataKey="year" hide />
      <Bar dataKey="ibm" stackId="a" fill="var(--ibm)" barSize={60} radius={8} isAnimationActive={false}>
        <LabelList content={inside("IBM", [short(before), short(now)], "#fff")} />
        <LabelList content={above([money(out ? before : item.mixed[0]), money(now)])} />
      </Bar>
      <Bar dataKey="left" stackId="a" barSize={60} radius={8} isAnimationActive={false} fill={out ? "transparent" : "var(--sold)"} stroke={out ? "var(--ink-3)" : "none"} strokeDasharray="5 5">
        <LabelList content={inside("Kyndryl", [out ? "taken out" : short(left), undefined], "var(--ink)")} />
      </Bar>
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

/** Wrong answers out of all the questions */
export function Track({ row, color = "var(--wrong)" }: { row: { name: string; count: number; of: number }; color?: string }) {
  return (
    <BarChart responsive accessibilityLayer={false} data={[row]} layout="vertical" className="track" style={{ height: 28 }} margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
      <XAxis type="number" hide domain={[0, row.of]} />
      <YAxis type="category" dataKey="name" hide />
      <Bar dataKey="count" fill={color} barSize={28} radius={6} />
    </BarChart>
  );
}
