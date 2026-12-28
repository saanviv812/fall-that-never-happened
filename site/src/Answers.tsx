import { change, money } from "./format";
import type { Reversal } from "./types";

/** The two answers, always together. The line in front is the same as in the chart. */
export function Answers({ item, sums }: { item: Reversal; sums?: boolean }) {
  const sum = ([a, b]: [number, number]) => `${money(a)} to ${money(b)}`;
  return (
    <dl className="answers">
      <div className="wrong"><dt>Two reports mixed</dt><dd><b>{change(item.mixed)}</b>{sums && <span>{sum(item.mixed)}</span>}<em>✕ Wrong</em></dd></div>
      <div className="right"><dt>One report</dt><dd><b>{change(item.same)}</b>{sums && <span>{sum(item.same)}</span>}<em>✓ Right</em></dd></div>
    </dl>
  );
}
