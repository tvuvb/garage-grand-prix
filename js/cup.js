// The cup: three races in the same car against the same rivals, one points table, kept between visits. Rules only: no page, no 3D. Runs in Node.
// A cup is plain data for the browser's storage: { v, car, difficulty, laps, field: [car ids], places: [[car ids, first to last], ...] }. places grows by one per race.
export const POINTS = [25, 18, 15, 12, 10, 8];
export const ROUNDS = ["monza", "budapest", "lemans"];

// Le Mans is more than twice as long as the others, so it takes a third of the laps
export const lapsAt = (cup, round) => ROUNDS[round] === "lemans" ? Math.max(1, Math.round(cup.laps / 3)) : cup.laps;
export const createCup = ({ car, difficulty, laps, rivals }) => ({ v: 1, car, difficulty, laps, field: [car, ...rivals], places: [] });
export const round = cup => cup.places.length;
export const over = cup => cup.places.length >= ROUNDS.length;
// counts a race; results is race.results()
export function score(cup, results) { return over(cup) ? cup : { ...cup, places: [...cup.places, results.map(r => r.id)] }; }

// [{ id, position, total, each: [points per race so far] }]. Equal points: the better places decide (more wins, then more seconds...), then the latest race.
export function standings(cup) {
  const rows = cup.field.map((id, i) => { const places = cup.places.map(p => p.indexOf(id)), each = places.map(p => POINTS[p] || 0); return { id, i, places, each, total: each.reduce((a, b) => a + b, 0) }; });
  const count = (r, p) => r.places.filter(q => q === p).length;
  rows.sort((a, b) => {
    if (a.total !== b.total) return b.total - a.total;
    for (let p = 0; p < cup.field.length; p++) if (count(a, p) !== count(b, p)) return count(b, p) - count(a, p);
    return (a.places.at(-1) ?? a.i) - (b.places.at(-1) ?? b.i);
  });
  return rows.map(({ id, each, total }, i) => ({ id, position: i + 1, total, each }));
}

// what came out of storage, or null if it can't be played (damaged, or with cars this device doesn't have)
export function restore(text, cars) {
  try {
    const c = JSON.parse(text), known = id => cars.some(k => k.id === id);
    const good = c && c.v === 1 && Array.isArray(c.field) && c.field.length > 1 && c.field.length <= POINTS.length && new Set(c.field).size === c.field.length && c.field.every(known) && c.field[0] === c.car
      && [0, 1, 2].includes(c.difficulty) && [1, 3, 5].includes(c.laps) && Array.isArray(c.places) && c.places.length <= ROUNDS.length
      && c.places.every(p => Array.isArray(p) && p.length === c.field.length && c.field.every(id => p.includes(id)));
    return good ? c : null;
  } catch { return null; }
}
