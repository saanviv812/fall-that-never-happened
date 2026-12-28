import { money, month, report } from "./format";
import type { Reversal } from "./types";

/** IBM's own two reports. The two numbers to use are marked. */
export function Reports({ company, name, item }: { company: number; name: string; item: Reversal }) {
  const papers = [
    { filing: item.mixedFrom[0], filed: item.mixedFiled[0], rows: [["2020", money(item.mixed[0]), "with Kyndryl"]] },
    { filing: item.sameFrom, filed: item.sameFiled, rows: [["2020", money(item.same[0]), "without Kyndryl"], ["2021", money(item.same[1]), "without Kyndryl"]] },
  ];
  return (
    <div className="papers">
      {papers.map((p) => (
        <div key={p.filing}><div className="paper">
          <p className="cover"><b>{name} annual report</b><a href={report(company, p.filing)}>Filed {month(p.filed)}</a></p>
          <table>
            <caption>Sales (revenue)</caption>
            <tbody>
              {p.rows.map(([year, amount, note]) => (
                <tr key={year}><th scope="row">{year}</th><td><b className={p.filing === item.sameFrom ? "used" : "old"}>{amount}</b><small>{note}</small></td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className={p.filing === item.sameFrom ? "right" : "plain"}>{p.filing === item.sameFrom ? "✓ Both years, counted the same way" : "2021 is not in this one"}</p></div>
      ))}
    </div>
  );
}
