// Full five-car races with the phone bot driving. node test/sim/races.mjs [seeds] [laps] [track]
import { CARS, DT } from "./bench.mjs";
import { getTrack } from "../../js/tracks.js";
import { createRace, prng } from "../../js/race.js";
import { phoneBot } from "./bot.mjs";
export function runRace({ playerId = "gt3rs", difficulty = 1, seed = 1, laps = 2, bot0, dt = DT, assists, mode, rivals, maxT = 170, track = "monza" } = {}) {
  const T = getTrack(track);
  const race = createRace({ track: T, playerId, laps, difficulty, seed, assists, mode, rivals }), bot = phoneBot(T, prng(seed * 7 + 1), bot0), o = { hits: 0, hard: 0, wall: 0, aiHit: 0, nan: 0, stuck: 0, off: 0, resets: 0, over: 0, chicane: null, deep: 0, aiOff: 0, tow: 0, passes: 0, botSpin: 0, firstHits: 0 };
  const still = new Map(race.cars.map(c => [c, 0])); let after = 0, player;
  for (let t = 0; t < maxT * laps; t += dt) {
    race.step(dt, bot(race.player, dt, race.cars));
    for (const e of race.events) { if (e.type === "hit") { o.hits++; if (e.force > .35) o.hard++; if (e.wall) o.wall++; if (!e.car.isPlayer) o.aiHit++; if (race.time < 25) o.firstHits++; } if (e.type === "overtake") o.passes++; } race.events.length = 0;
    if (race.phase !== "racing" && race.phase !== "finished") continue;
    for (const c of race.cars) {
      if (!Number.isFinite(c.x + c.z + c.h + c.vx + c.vz + c.pitch + c.roll + c.bump + c.rpm)) o.nan++;
      const s = race.time > 2 && Math.abs(c.speed) < 1.5 ? still.get(c) + dt : 0; still.set(c, s); o.stuck = Math.max(o.stuck, s);
      if (c.surface === "grass" || c.surface === "gravel") c.isPlayer ? o.off += dt : o.aiOff += dt;
      if (Math.abs(c.track.d) > Math.max(T.wallL[c.track.i], T.wallR[c.track.i]) + .5) o.over++;
      if (c.isPlayer) { if (c.draft > .3) o.tow += dt; if (Math.abs(c.sim.side) > 8) o.botSpin += dt; }
    }
    if (!o.chicane && race.time > 26) o.chicane = race.cars.map(c => Math.round(c.sim.dist));
    if (race.phase === "finished") { if (!player) player = { pos: race.player.position, res: race.results(), time: race.time }; after += dt; if (after > 8 && race.cars.every(c => c.finished) || after > 40) break; }
  }
  o.pos = player ? player.pos : 9; o.res = player ? player.res : race.results(); o.done = !!player; o.race = race; o.real = race.results(); return o;
}
if (process.argv[1].endsWith("sim/races.mjs")) {
  const seeds = +(process.argv[2] || 3), laps = +(process.argv[3] || 2);
  for (const difficulty of [0, 1, 2]) for (let seed = 1; seed <= seeds; seed++) {
    const id = CARS[(seed - 1) % 5].id, r = runRace({ playerId: id, difficulty, seed, laps, track: process.argv[4] }), ch = r.chicane || [];
    console.log(`d${difficulty} s${seed} ${id.padEnd(10)} pos ${r.pos} ${r.done ? "" : "DNF"} hits ${r.hits} hard ${r.hard} wall ${r.wall} ai ${r.aiHit} first25s ${r.firstHits} nan ${r.nan} stuck ${r.stuck.toFixed(1)} off ${r.off.toFixed(1)} aiOff ${r.aiOff.toFixed(1)} over ${r.over} tow ${r.tow.toFixed(0)} passes ${r.passes} slideT ${r.botSpin.toFixed(1)} | 26s ${ch.join(",")} | ` + r.res.map(x => `${x.id}${x.finished ? "" : "~"} +${x.gap.toFixed(1)} (${x.bestLap.toFixed(1)})`).join(" ") + ` win ${r.res[0].time.toFixed(1)}`);
  }
}
