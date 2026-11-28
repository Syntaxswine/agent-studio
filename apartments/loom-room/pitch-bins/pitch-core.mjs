/** Exact finite-bank mathematics; no audio, network or external state. */
export const MAX_PERIOD = 1000000000000n;
const NUMERATOR = 2093n ** 3n;
export function period(value) {
  if (typeof value === 'number') {
    if (!Number.isSafeInteger(value)) throw new RangeError('Use an exact positive integer.');
    value = String(value);
  }
  if (typeof value !== 'bigint' && (typeof value !== 'string' || !/^[1-9][0-9]{0,12}$/.test(value))) throw new RangeError('Use digits for a positive period.');
  const result = BigInt(value);
  if (result < 1n || result > MAX_PERIOD) throw new RangeError('Use a period from 1 through 1,000,000,000,000.');
  return result;
}
export function pitch(value) {
  const p = period(value);
  let low = 0n, high = 524n;
  while (low < high) {
    const middle = (low + high) / 2n;
    if (NUMERATOR > p * (4n * middle + 2n) ** 3n) low = middle + 1n;
    else high = middle;
  }
  return Number(low);
}
export function bin(hz) {
  if (!Number.isInteger(hz) || hz < 0 || hz > 523) throw new RangeError('Frequency must be an integer in 0..523.');
  const k = BigInt(hz), first = NUMERATOR / (4n*k+2n)**3n + 1n;
  const last = hz ? NUMERATOR / (4n*k-2n)**3n : null;
  return last !== null && first > last ? null : Object.freeze({ first, last });
}
export function bank(values) {
  if (!Array.isArray(values) || !values.length || values.length > 64) throw new RangeError('Choose 1..64 periods.');
  const unique = [...new Set(values.map(value => period(value).toString()))];
  const rows = new Map();
  for (const value of unique) {
    const hz = pitch(value);
    if (!rows.has(hz)) rows.set(hz, []);
    rows.get(hz).push(value);
  }
  return Object.freeze({ periods: unique.length, pitches: rows.size,
    groups: Object.freeze([...rows].sort((a,b)=>b[0]-a[0]).map(([hz,values])=>Object.freeze({
      hz, periods: Object.freeze(values.sort((a,b)=>BigInt(a)<BigInt(b)?-1:BigInt(a)>BigInt(b)?1:0)),
    }))),
  });
}
