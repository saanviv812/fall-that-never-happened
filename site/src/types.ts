export type Reversal = {
  measure: string;
  years: [string, string];
  mixed: [number, number];
  mixedFrom: [string, string];
  mixedFiled: [string, string];
  same: [number, number];
  sameFrom: string;
  sameFiled: string;
};
export type Company = { id: number; name: string; checked: number; reversed: Reversal[] };
