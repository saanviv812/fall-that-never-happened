import { change } from "./format";
import { Pair } from "./charts";
import type { Reversal } from "./types";

/** The two answers side by side, each with the two numbers behind it */
export function Answers({ item }: { item: Reversal }) {
  return (
    <div className="answers">
      <div className="wrong"><h4>Two reports mixed</h4><Pair item={item} values={item.mixed} kind="wrong" /><b>{change(item.mixed)}</b><em>✕ Wrong</em></div>
      <div className="right"><h4>Both years from one report</h4><Pair item={item} values={item.same} kind="right" /><b>{change(item.same)}</b><em>✓ Right</em></div>
    </div>
  );
}
