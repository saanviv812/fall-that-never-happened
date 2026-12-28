import { useState } from "react";
import { Near, Parts } from "./Near";
import { change } from "./format";
import type { Reversal } from "./types";

/** The reader takes Kyndryl out of 2020 and sees the answer change */
export function TakeOut({ item }: { item: Reversal }) {
  const [out, setOut] = useState(false);
  return (
    <figure className="takeout">
      <Near height={244}><Parts item={item} out={out} /></Near>
      <figcaption className="hidden">2020: IBM $55.18 billion and Kyndryl's part $18.44 billion, $73.62 billion together. 2021: IBM $57.35 billion.</figcaption>
      <div className={out ? "verdict right" : "verdict wrong"} aria-live="polite">
        <p><b>{change(out ? item.same : item.mixed)}</b> <em>{out ? "✓ Right" : "✕ Wrong"}</em></p>
        <p>{out ? "The same business in both years." : "2020 has Kyndryl in it and 2021 does not."}</p>
      </div>
      <button className="action" onClick={() => setOut(!out)}>{out ? "Put Kyndryl back" : "Take Kyndryl out of 2020"}</button>
    </figure>
  );
}
