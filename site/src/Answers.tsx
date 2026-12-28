import { change } from "./format";
import { Near, Pair } from "./Near";
import type { Reversal } from "./types";

/** The two answers side by side, each with the two numbers behind it */
export function Answers({ item }: { item: Reversal }) {
  return (
    <div className="answers">
      <div className="wrong"><h4>Two reports mixed</h4><Near height={210}><Pair item={item} values={item.mixed} kind="wrong" /></Near><b>{change(item.mixed)}</b><em>✕ Wrong</em></div>
      <div className="right"><h4>Both years from one report</h4><Near height={210}><Pair item={item} values={item.same} kind="right" /></Near><b>{change(item.same)}</b><em>✓ Right</em></div>
    </div>
  );
}
