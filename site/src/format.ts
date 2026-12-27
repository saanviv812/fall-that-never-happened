export function money(value: number): string {
  const size = Math.abs(value);
  const [div, unit] = size >= 1e9 ? [1e9, " billion"] : size >= 1e6 ? [1e6, " million"] : [1, ""];
  const digits = div === 1 ? 0 : 2;
  return `${value < 0 ? "−" : ""}$${(size / div).toLocaleString("en-US", { minimumFractionDigits: digits, maximumFractionDigits: digits })}${unit}`;
}

/** Up 3.9% / Down 22.1% */
export function change([last, now]: [number, number]): string {
  if (last > 0 && now < 0) return "From profit to loss";
  const growth = (now / last - 1) * 100;
  if (growth === 0) return "No change";
  if (Math.abs(growth) < 0.05) return `${growth < 0 ? "Down" : "Up"} less than 0.1%`;
  return `${growth < 0 ? "Down" : "Up"} ${Math.abs(growth).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 })}%`;
}

export const month = (day: string) => new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", { month: "long", year: "numeric", timeZone: "UTC" });

/** "2021", or "June 2021" when the fiscal year does not end in December */
export const year = (day: string) => (day.slice(5, 7) === "12" ? day.slice(0, 4) : month(day));

export const report = (company: number, filing: string) =>
  `https://www.sec.gov/Archives/edgar/data/${company}/${filing.replaceAll("-", "")}/${filing}-index.htm`;
