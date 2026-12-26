// AI solo laps (standing start + flying laps) per car at a given pace: node test/sim/solo.mjs [pace] [car]
import { track, CARS, DT } from "./bench.mjs";
import { createRace } from "../../js/race.js";
import { speedProfile } from "../../js/ai.js";
export function solo(id, pace = 1, laps = 2, trace, T = track) {
  const race = createRace({ track: T, playerId: id, laps, mode: "trial", seed: 1 }), c = race.player, D = race.drivers[0];
  D.level = { pace, throttle: 1, err: 0, spread: 0 }; D.form = 1; D.bias = 0; c.finished = true;             // "finished" hands the car to the AI
  const times = []; let last = 1, off = 0, hits = 0, maxE = 0, slide = 0;
  for (let t = 0; t < Math.max(130, T.length * .022) * laps + 20 && times.length < laps; t += DT) {
    race.step(DT); if (c.lap !== last) { times.push(race.time); last = c.lap; }
    if (c.surface === "grass" || c.surface === "gravel") off += DT; slide = Math.max(slide, Math.abs(c.sim.side));
    for (const e of race.events) if (e.type === "hit") hits++; race.events.length = 0;
    if (trace) trace(race, c, D);
  }
  return { times: times.map((v, i) => v - (times[i - 1] || 0)), off, hits, slide, ideal: speedProfile(T, c.spec).time };
}
if (process.argv[1].endsWith("solo.mjs")) {
  const pace = +(process.argv[2] || 1);
  for (const c of CARS) { const r = solo(c.id, pace, 3); console.log(c.id.padEnd(11), "laps", r.times.map(v => v.toFixed(2)).join(" "), " profile", r.ideal.toFixed(2), " off", r.off.toFixed(2), "hits", r.hits, "side", r.slide.toFixed(1)); }
}
