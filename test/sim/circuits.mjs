// Which car suits which circuit? Clean computer laps with the real game physics. node test/sim/circuits.mjs [circuit ...]
// Circuit maps: github.com/TUMFTM/racetrack-database (LGPL-3.0).
import fs from "node:fs";
import { CARS } from "./bench.mjs";
import { createTrack } from "../../js/track.js";
import { getTrack, TRACKS } from "../../js/tracks.js";
import { solo } from "./solo.mjs";
const dir = new URL("./circuits/", import.meta.url), rd = f => fs.readFileSync(new URL(f, dir), "utf8").trim().split("\n").filter(l => l[0] !== "#").map(l => l.split(",").map(Number));
const load = n => TRACKS.some(t => t.name === n) ? getTrack(n.toLowerCase()) : createTrack({ name: n, centre: rd(n + ".csv"), line: rd(n + "-line.csv") });
export function lapTimes(name) { const T = load(name); return Object.fromEntries(CARS.map(c => { const r = solo(c.id, .95, 2, null, T); return [c.id, { lap: r.times[1], off: r.off }]; })); }
if (process.argv[1].endsWith("circuits.mjs")) for (const n of process.argv.length > 2 ? process.argv.slice(2) : ["Monza", "Budapest", "BrandsHatch", "Suzuka", "Catalunya"]) {
  const r = lapTimes(n), b = Math.min(...Object.values(r).map(q => q.lap)); console.log(n.padEnd(12), Object.entries(r).sort((a, c) => a[1].lap - c[1].lap).map(([id, q]) => `${id} ${q.lap.toFixed(1)} +${((q.lap / b - 1) * 100).toFixed(1)}%${q.off > .5 ? " off " + q.off.toFixed(0) : ""}`).join("  "));
}
