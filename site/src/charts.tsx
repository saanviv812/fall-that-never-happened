import { Area, AreaChart, Bar, BarChart, CartesianGrid, Line, LineChart, Tooltip, XAxis, YAxis } from "recharts";
import type { TooltipContentProps } from "recharts";
import charts from "../../results/charts.json";
import { money, year } from "./format";
import type { Reversal } from "./types";

const IBM = charts.ibm as unknown as { filing: string; filed: string; values: Record<string, number> }[];
const billion = (v: number) => money(v).replace(" billion", "B").replace(" million", "M");
const WRONG = "var(--c-wrong)", RIGHT = "var(--c-right)", TEXT = { fill: "currentColor", fontSize: 14 };

/** A label for chosen points only. Recharts gives the place of each point. */
function pointLabel(texts: Record<number, string>, side: "above" | "below" | ((i: number) => "above" | "below"), anchors: Record<number, "start" | "end"> = {}) {
  return (p: { index?: number; x?: number | string; y?: number | string }) => {
    const text = p.index === undefined ? undefined : texts[p.index];
    if (!text) return <g />;
    return <text x={Number(p.x)} y={Number(p.y) + ((typeof side === "function" ? side(p.index!) : side) === "above" ? -14 : 26)} textAnchor={anchors[p.index!] ?? "middle"} dx={anchors[p.index!] === "start" ? -4 : anchors[p.index!] === "end" ? 6 : 0} fill="currentColor" fontSize={15} fontWeight={600}>{text}</text>;
  };
}

/** IBM: each year as first printed, then 2021 reached in two ways */
export function Fall() {
  const values = new Map<string, number>();
  for (const r of IBM) for (const [y, v] of Object.entries(r.values)) if (!values.has(y)) values.set(y, v);
  const newer = IBM.find((r) => r.filed.startsWith("2022"))!.values;
  const rows = [2016, 2017, 2018, 2019, 2020, 2021].map((y) => ({
    year: y,
    printed: y <= 2020 ? values.get(String(y)) : undefined,
    mixed: y >= 2020 ? values.get(String(y)) : undefined,
    one: y >= 2020 ? newer[y] : undefined,
  }));
  return (
    <LineChart responsive data={rows} className="chart" style={{ height: "clamp(260px, 42vh, 400px)" }} margin={{ top: 36, right: 44, bottom: 0, left: 44 }}>
      <XAxis dataKey="year" axisLine={false} tickLine={false} tick={TEXT} tickMargin={10} />
      <YAxis hide domain={[45e9, 85e9]} />
      <Line dataKey="printed" stroke="currentColor" strokeWidth={4} dot={{ r: 5, fill: "currentColor", strokeWidth: 0 }} activeDot={false} label={pointLabel({ 0: billion(rows[0].printed!), 4: billion(rows[4].printed!) }, "above", { 4: "start" })} />
      <Line dataKey="mixed" stroke={WRONG} strokeWidth={4} strokeDasharray="2 9" strokeLinecap="round" dot={false} activeDot={false} />
      <Line dataKey="one" stroke={RIGHT} strokeWidth={4} dot={{ r: 5, fill: RIGHT, strokeWidth: 0 }} activeDot={false} label={pointLabel({ 4: billion(rows[4].one!), 5: billion(rows[5].one!) }, "below", { 4: "end" })} />
    </LineChart>
  );
}

/** Any company: the same two years, reached in two ways */
export function TwoWays({ item }: { item: Reversal }) {
  const rows = [0, 1].map((i) => ({ year: year(item.years[i]), mixed: item.mixed[i], one: item.same[i] }));
  const all = [...item.mixed, ...item.same], low = Math.min(...all), high = Math.max(...all), room = (high - low) * 0.12;
  const label = (line: "mixed" | "one", i: number) => {
    const [mine, other] = line === "mixed" ? [item.mixed[i], item.same[i]] : [item.same[i], item.mixed[i]];
    return mine === other && line === "mixed" ? "" : billion(mine);
  };
  /** The higher of the two amounts has its label above. Where the lines meet, the label goes on the side with room. */
  const side = (line: "mixed" | "one") => (i: number) => {
    const [mine, other] = line === "mixed" ? [item.mixed, item.same] : [item.same, item.mixed];
    if (mine[i] !== other[i]) return mine[i] > other[i] ? "above" : "below";
    return mine[i] >= Math.max(mine[1 - i], other[1 - i]) || (mine[i] - low) / (high - low || 1) > 0.5 ? "above" : "below";
  };
  return (
    <LineChart key={`${item.sameFrom} ${item.years[1]} ${item.measure}`} responsive data={rows} className="chart" style={{ height: 260 }} margin={{ top: 34, right: 56, bottom: 4, left: 56 }}>
      <XAxis dataKey="year" axisLine={false} tickLine={false} tick={TEXT} tickMargin={12} />
      <YAxis hide domain={[low - room, high + room]} />
      <Line dataKey="mixed" stroke={WRONG} strokeWidth={4} strokeDasharray="2 9" strokeLinecap="round" dot={{ r: 4, fill: WRONG, strokeWidth: 0, strokeDasharray: "none" }} activeDot={false} label={pointLabel({ 0: label("mixed", 0), 1: label("mixed", 1) }, side("mixed"))} />
      <Line dataKey="one" stroke={RIGHT} strokeWidth={4} dot={{ r: 5, fill: RIGHT, strokeWidth: 0 }} activeDot={false} label={pointLabel({ 0: label("one", 0), 1: label("one", 1) }, side("one"))} />
    </LineChart>
  );
}

const inHundred = (h: { count: number; of: number }) => (h.count / h.of) * 100;

function HistoryTip({ active, payload }: TooltipContentProps) {
  const h = payload?.[0]?.payload as { years: number; count: number; of: number } | undefined;
  return active && h ? <p className="tip">{h.years === 1 ? "1 year" : `${h.years} years`}: {h.count} of {h.of.toLocaleString("en-US")} companies</p> : null;
}

/** The longer the history, the more companies have a wrong year in it */
export function History() {
  const rows = charts.history.map((h) => ({ ...h, share: inHundred(h) }));
  const last = rows.length - 1;
  return (
    <AreaChart responsive data={rows} className="chart" style={{ height: "clamp(240px, 38vh, 340px)" }} margin={{ top: 34, right: 44, bottom: 0, left: 24 }}>
      <CartesianGrid vertical={false} stroke="var(--hairline)" />
      <XAxis dataKey="years" axisLine={false} tickLine={false} tick={TEXT} tickMargin={10} tickFormatter={(y: number) => (y === 1 ? "1 year" : y === 10 ? "10 years" : String(y))} interval="preserveStartEnd" padding={{ left: 20 }} />
      <YAxis hide domain={[0, 15]} />
      <Tooltip content={HistoryTip} cursor={{ stroke: "var(--ink-3)" }} />
      <Area dataKey="share" stroke="var(--c-wrong)" strokeWidth={4} fill="var(--c-wrong)" fillOpacity={0.12} label={pointLabel({ 0: `${rows[0].share.toFixed(0)} in 100`, [last]: `${rows[last].share.toFixed(0)} in 100` }, "above")} />
    </AreaChart>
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
            <Bar dataKey="count" fill="var(--c-wrong)" barSize={28} radius={6} />
          </BarChart>
        </div>
      ))}
    </div>
  );
}
