// All driving checks with pass/fail: node test/sim/run.mjs   (about half a minute)
import { existsSync, readdirSync, statSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { track as T, CARS, DT, straight, braking, cornering, slideTest, onPad, drive, pad } from "./bench.mjs";
import { lapTimes } from "./circuits.mjs";
import { solo } from "./solo.mjs";
import { runRace } from "./races.mjs";
import { phoneBot, lineBot } from "./bot.mjs";
import { getTrack } from "../../js/tracks.js";
import { LEVELS } from "../../js/ai.js";
import { lineGuide, warn } from "../../js/line.js";
import { goals, medal } from "../../js/medals.js";
import { createRecorder, createReplay } from "../../js/ghost.js";
import { createGaps } from "../../js/gaps.js";
import { createRace, prng, FIELD } from "../../js/race.js";
import { createCup, restore, round, over, score, standings, lapsAt, ROUNDS } from "../../js/cup.js";
import { ENGINES, REF, engineLoop } from "../../js/audio.js";
import { createCameraRig } from "../../js/camera.js";
import { assist } from "../../js/physics.js";
let bad = 0; const ok = (name, pass, info = "") => { if (!pass) bad++; console.log(`${pass ? "ok  " : "FAIL"} ${name}${info ? "  " + info : ""}`); };
const f1 = v => v.toFixed(1), spec = id => CARS.find(c => c.id === id), by = fn => Object.fromEntries(CARS.map(c => [c.id, fn(c)]));

// ── car figures keep the real order where it matters ──
const S = by(straight), B = by(c => braking(c, 100)), C = by(c => cornering(c, 150).g);
ok("top speed order One:1 > P1 > SV > AMG > GT3 RS", S.one1.top > S.p1gtr.top && S.p1gtr.top > S.murcielago.top && S.murcielago.top > S.amggt.top && S.amggt.top > S.gt3rs.top, CARS.map(c => f1(S[c.id].top)).join(" "));
ok("GT3 RS brakes shortest, SV longest", Math.min(...Object.values(B)) === B.gt3rs && Math.max(B.gt3rs, B.p1gtr, B.amggt) < B.murcielago, CARS.map(c => f1(B[c.id])).join(" "));
ok("GT3 RS then P1 corner best", C.gt3rs > C.p1gtr && C.p1gtr > Math.max(C.one1, C.amggt, C.murcielago), CARS.map(c => C[c.id].toFixed(2)).join(" "));
// An accelerator signal must never override automatic lift, even if a controller is held down.
{
  const throttle = (raw, auto = true) => {
    const c = onPad(spec("one1"), 40);
    for (let i = 0; i < 120; i++) assist(c, raw, DT, true, auto, false);
    return c.throttle;
  };
  const corner = throttle({ steer: 1 });
  ok("automatic throttle lifts at full lock with or without a pedal signal",
    corner > .34 && corner < .36 && throttle({ steer: 1, throttle: 1 }) === corner && throttle({}) === 1);
  ok("automatic throttle yields to the brake and drift, manual throttle stays analog",
    throttle({ throttle: 1, brake: .5 }) === 0 && throttle({ handbrake: 1 }) === .75 && throttle({ throttle: .4 }, false) === .4);
}
// ── slides ──
for (const c of CARS) { const s = slideTest(c); ok(`${c.id} handbrake slide holds 2 s and recovers`, s.max > 15 && s.max < 60 && s.held > 1.6 && s.tRec > 0 && s.tRec < 1.6 && s.peakAfter < 6, `max ${f1(s.max)}° held ${f1(s.held)} s, ${f1(s.vEnd)} km/h after, straight in ${f1(s.tRec)} s`); }
for (const c of CARS) {                      // quick full left-right thumb flicks at 200 km/h must not spin the car
  const car = onPad(c, 55), raw = { steer: 0, throttle: 0, brake: 0, handbrake: 0 }; let worst = 0;
  for (let t = 0; t < 6; t += DT) { raw.steer = t < 4 ? (Math.floor(t / .45) % 2 ? -1 : 1) : 0; raw.brake = t > 2 && t < 2.6 ? 1 : 0; drive(car, raw, { auto: true }); worst = Math.max(worst, Math.abs(car.sim.side / Math.max(car.speed, 1))); }
  ok(`${c.id} survives full thumb flicks + brake at 200`, worst < .4 && Math.abs(car.yawRate) < .1, `largest slide ${f1(worst * 57.3)}°`);
}
for (const c of CARS) {                      // without the steering help the car must still be a car
  const car = onPad(c, 40), raw = { steer: .5, throttle: .3, brake: 0, handbrake: 0 }; for (let t = 0; t < 3; t += DT) drive(car, raw, { help: false });
  ok(`${c.id} corners with every aid off`, Number.isFinite(car.x) && Math.abs(car.yawRate) > .2, `${f1(Math.abs(car.sim.side / car.speed) * 57.3)}° drift`);
}

// distance of a point to the inside of the barrier beside it (negative = outside)
function wallRoom(c) {
  const n = T.n, i0 = c.track.i, right = c.track.d > 0, W = right ? T.wallR : T.wallL, sd = right ? 1 : -1; let best = 1e9;
  const P = i => { const j = (i + n) % n; return [T.x[j] + Math.sin(T.h[j]) * W[j] * sd, T.z[j] + Math.cos(T.h[j]) * W[j] * sd]; };
  for (let q = -14; q < 14; q++) { const [ax, az] = P(i0 + q), [bx, bz] = P(i0 + q + 1), dx = bx - ax, dz = bz - az, u = Math.max(0, Math.min(1, ((c.x - ax) * dx + (c.z - az) * dz) / (dx * dx + dz * dz || 1))); best = Math.min(best, Math.hypot(ax + dx * u - c.x, az + dz * u - c.z)); }
  return Math.abs(c.track.d) > W[i0] ? -best : best;
}
// ── help and goals ──
{ // the racing line: following nothing but its colours gives clean laps, in every car on every circuit
  for (const id of ["monza", "budapest", "lemans", "lemans-straight"]) {
    const L = getTrack(id), info = []; let pass = true;
    for (const c of CARS) {
      const r = createRace({ track: L, playerId: c.id, mode: "trial", laps: 2, seed: 1, assists: { autoThrottle: false } }), bot = lineBot(L, c, prng(5)), list = goals(L, c); let off = 0, hits = 0;
      for (let t = 0; t < Math.max(320, L.length * .045) && r.phase !== "finished"; t += DT) { r.step(DT, bot(r.player, DT)); if (r.player.surface === "grass" || r.player.surface === "gravel") off += DT; for (const e of r.events) if (e.type === "hit") hits++; r.events.length = 0; }
      const best = r.player.bestLap; pass &&= r.phase === "finished" && !hits && off < 4 && medal(best, list) >= 1; info.push(`${c.id} ${f1(best)}${off > .05 ? ` (${f1(off)} s off)` : ""}`);
    }
    ok(`${id}: braking by the colours of the racing line gives clean laps worth a medal`, pass, info.join(" "));
  }
  // red where this car must brake, from where it must brake, and green once it is slow enough
  const G = lineGuide(T, spec("one1")), z = G.kind.findIndex((k, i) => k === 2 && G.kind[(i + T.n - 1) % T.n] !== 2), q = z + 12, u = G.peak[z];
  ok("racing line: green before the braking point, red after it, green again when slow", warn(G, z - 8, u, 0, 40) < .5 && warn(G, q, u, 0, 60) > 1.9 && warn(G, q, G.v[q] - 1, 0, 10) === 0);
}
{ // medals: harder and harder, and as hard for one car as for another
  const all = ["monza", "budapest", "lemans", "lemans-straight"].map(id => CARS.map(c => goals(getTrack(id), c))).flat(), S1 = solo("gt3rs", LEVELS[0].pace, 2).times[1], S2 = solo("gt3rs", LEVELS[1].pace, 2).times[1], S3 = solo("gt3rs", LEVELS[2].pace, 2).times[1], g = goals(T, spec("gt3rs"));
  ok("medals: gold is quicker than silver, silver than bronze", all.every(l => l.length === 3 && l[0].time > l[1].time && l[1].time > l[2].time));
  ok("medals: a Fair rival's lap earns silver, a Hard one's gold, an Easy one's about bronze", medal(S2, g) === 2 && medal(S3, g) === 3 && Math.abs(S1 / g[0].time - 1) < .02 && medal(0, g) === 0, `${f1(S1)} ${f1(S2)} ${f1(S3)} against ${g.map(q => q.time).join(" ")}`);
}
{ // the ghost drives the recorded lap again
  const r = createRace({ track: T, playerId: "p1gtr", mode: "trial", laps: 3, seed: 1 }), bot = phoneBot(T, prng(5)), rec = createRecorder(), drove = []; let first = null, from = 0;
  for (let t = 0; t < 400 && r.phase !== "finished"; t += DT) {
    r.step(DT, bot(r.player, DT)); rec.step(r.player); const p = r.player; if (p.lap === 2) drove.push([p.lapTime, p.x, p.z, p.h]); if (p.lap === 3 && !first) { first = JSON.parse(JSON.stringify(rec.lap)); from = p.lastLap; break; } r.events.length = 0;
  }
  const g = createReplay(first); let far = 0, turn = 0; for (const [t, x, z, h] of drove) { if (!g.at(t)) continue; far = Math.max(far, Math.hypot(g.pose.x - x, g.pose.z - z)); turn = Math.max(turn, Math.abs(Math.sin((g.pose.h - h) / 2))); }
  ok("ghost: a saved lap plays back where it was driven", first.time === from && far < .25 && turn < .02 && !g.at(from + .1) && !g.at(-.1) && g.at(from), `within ${(far * 100).toFixed(0)} cm, ${(JSON.stringify(first).length / 1024).toFixed(1)} KB`);
}
{ // gaps: seconds, like a timing screen
  const r = createRace({ track: T, playerId: "gt3rs", laps: 2, difficulty: 1, seed: 3 }), bot = phoneBot(T, prng(2)), gaps = createGaps(r), marks = new Map(); let worst = 0, n = 0;
  for (let t = 0; t < 120; t += DT) {
    const was = r.cars.map(c => c.sim.dist); r.step(DT, bot(r.player, DT, r.cars)); r.events.length = 0; gaps.update();
    r.cars.forEach((c, i) => { if (was[i] < 3000 && c.sim.dist >= 3000) { for (const [o, at] of marks) { worst = Math.max(worst, Math.abs(gaps.between(o, c) - (r.time - at))); n++; } marks.set(c, r.time); } });
  }
  ok("gaps: the seconds shown are the seconds between two cars at the same place", n === 10 && worst < .12, `${n} pairs, at most ${worst.toFixed(2)} s out`);
}
// ── off the road ──
for (const kind of ["grass", "gravel"]) {
  const soft = { ...pad, surface: () => kind }; let out = 0, slow = 99, top = 0;
  for (const c of CARS) { const a = onPad(c, 0), b = onPad(c, 60); let t10 = 0; for (let t = 0; t < 20; t += DT) { drive(a, { throttle: 1 }, { T: soft }); if (!t10 && a.speed > 8) t10 = t; if (t < 3) drive(b, { throttle: 1 }, { T: soft }); } out = Math.max(out, t10 || 99); slow = Math.min(slow, 60 - b.speed); top = Math.max(top, a.speed); }
  ok(`${kind} slows cars but lets them out`, out < 5 && top < (kind === "grass" ? 62 : 40) && (kind === "grass" || slow > 15), `0-30 km/h in at most ${f1(out)} s, flat-out speed at most ${f1(top * 3.6)} km/h, 216 km/h drops by at least ${f1(slow * 3.6)} in 3 s`);
}
{ // slipstream and reverse
  const c = onPad(spec("gt3rs"), 70), d = onPad(spec("gt3rs"), 70); for (let t = 0; t < 8; t += DT) { c.draft = 1; drive(c, { throttle: 1 }); drive(d, { throttle: 1 }); } ok("the tow is clear", c.speed - d.speed > 3 && c.speed - d.speed < 12, `+${f1((c.speed - d.speed) * 3.6)} km/h after 8 s, ${f1(c.x - d.x)} m gained`);
  const r = onPad(spec("amggt"), 3); for (let t = 0; t < 3; t += DT) drive(r, { brake: 1 }, { auto: true }); const v = r.speed; for (let t = 0; t < 2; t += DT) drive(r, {}, { auto: true }); ok("holding the brake reverses, letting go drives on", v < -3 && r.speed > 2, `${f1(v)} then ${f1(r.speed)} m/s`);
}
// ── walls: many angles, speeds and places ──
{
  let n = 0, pinned = 0, through = 0, nan = 0, worst = 99, keep = 0, shallow = 0; const race = createRace({ track: T, playerId: "one1", mode: "trial", laps: 99, seed: 1 }), c = race.player;
  for (const dt of [1 / 120, 1 / 60]) for (const id of ["one1", "amggt"]) for (const v of [8, 30, 60, 120]) for (const deg of [4, 12, 25, 45, 70, 90, 150]) for (const s of [300, 640, 690, 1100, 1900, 2260, 3750, 4900]) for (const side of [-1, 1]) {
    c.spec = spec(id); T.at(s, 0, c.track); const h = c.track.h - side * deg / 57.3; c.x = c.track.x; c.z = c.track.z; c.h = h; c.vx = Math.cos(h) * v; c.vz = -Math.sin(h) * v; c.speed = v; c.yawRate = 0; c.sim.side = 0; c.sim.slide = 0; c.sim.reverse = false; c.gear = 3; T.locate(c.x, c.z, null, c.track);
    const s0 = c.track.s; let hit = 0, wait = 0, before = v; n++;
    for (let t = 0; t < 7; t += dt) {
      race.step(dt, { steer: t < 1.5 ? 0 : Math.max(-1, Math.min(1, Math.asin(Math.sin(c.h - c.track.h)) * 2)), throttle: 0, brake: 0, handbrake: 0 });
      if (!Number.isFinite(c.x + c.vx + c.h)) nan++; { const w = wallRoom(c); if (w < worst) { worst = w; if (process.env.V) console.log("room", w.toFixed(2), id, s, side, v, deg, dt, "t", t.toFixed(3), "at", c.track.s.toFixed(1), c.track.d.toFixed(1), "h", ((c.h - c.track.h) * 57).toFixed(0)); } }
      if (race.events.length) { if (!hit && t < 1.6 && s === 300 && deg <= 12 && v >= 30) hit = before; race.events.length = 0; } if (hit && ++wait === Math.round(.3 / dt)) { keep += c.speed / hit; shallow++; }
      before = c.speed;
    }
    let ds = Math.abs(c.track.s - s0); ds = Math.min(ds, T.length - ds); if (ds < 12 && Math.hypot(c.vx, c.vz) < 3) { pinned++; if (process.env.V) console.log("pinned", id, s, side, v, deg, dt); }
  }
  ok(`${n} wall hits: nothing passes through`, worst > .8 && !nan, `closest centre to the wall ${f1(worst)} m, NaN ${nan}`); ok("no car stays pinned with automatic throttle", pinned === 0, `${pinned} pinned`); ok("scrapes keep their speed", keep / shallow > .85, `${(keep / shallow * 100).toFixed(0)} % left after a shallow hit`);
}
// ── pile-up: five cars dropped on one spot, and rammed at speed ──
{
  let deep = 0, spin = 0, nan = 0;
  for (let seed = 1; seed <= 20; seed++) {
    const r = createRace({ track: T, playerId: "gt3rs", seed, laps: 9 }), rnd = prng(seed); while (r.phase !== "racing") r.step(DT);
    r.cars.forEach((c, i) => { const p = T.at(1500 + i * 3 + rnd() * 2, (rnd() - .5) * 4); c.x = p.x; c.z = p.z; c.h = p.h + (rnd() - .5) * (seed % 3); const v = rnd() * 60; c.vx = Math.cos(c.h) * v; c.vz = -Math.sin(c.h) * v; c.speed = v; T.locate(c.x, c.z, null, c.track); c.sim.lastS = c.track.s; });
    for (let t = 0; t < 12; t += DT) { r.step(DT, {}); r.events.length = 0; for (const c of r.cars) { if (!Number.isFinite(c.x + c.h)) nan++; spin = Math.max(spin, Math.abs(c.yawRate)); }
      if (t > 3) for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) deep = Math.max(deep, 1.6 - Math.hypot(r.cars[i].x - r.cars[j].x, r.cars[i].z - r.cars[j].z)); }
  }
  ok("pile-ups untangle", nan === 0 && deep < .1 && spin < 6, `overlap ${f1(Math.max(deep, 0))} m, fastest spin ${f1(spin)} rad/s`);
}
// ── solo laps ──
{ const r = by(c => solo(c.id, .95, 1)), t = CARS.map(c => r[c.id].times[0]); ok("clean AI laps, no walls", CARS.every(c => r[c.id].off < .5 && !r[c.id].hits)); const b = lapTimes("Budapest"), M = Object.fromEntries(CARS.map((c, i) => [c.id, t[i]])), show = r => CARS.map(c => `${c.id} ${f1(r[c.id])}`).join(" ");
  ok("Monza suits power: One:1, P1 GTR, GT3 RS, then the other two", M.one1 < M.p1gtr && M.p1gtr < M.gt3rs && M.gt3rs < Math.min(M.murcielago, M.amggt), show(M));
  ok("twisty Budapest suits the GT3 RS", CARS.every(c => c.id === "gt3rs" || b[c.id].lap > b.gt3rs.lap), show(Object.fromEntries(CARS.map(c => [c.id, b[c.id].lap])))); }
{ // rivals at Fair, with the slowest car as the player: the favourite of each circuit wins most often, but not always
  const wins = track => { const w = {}; for (let seed = 1; seed <= 16; seed++) { const id = runRace({ playerId: "amggt", difficulty: 1, seed, laps: 3, track }).real.find(r => r.id !== "amggt").id; w[id] = (w[id] || 0) + 1; } return w; };
  const m = wins("monza"), b = wins("budapest"), top = (w, id) => w[id] >= 8 && w[id] < 16 && Object.values(w).every(v => v <= w[id]);
  ok("races follow the circuit: One:1 at Monza, GT3 RS at Budapest", top(m, "one1") && top(b, "gt3rs"), JSON.stringify([m, b])); }
// ── the cup ──
{
  const ids = CARS.map(c => c.id), five = ids.slice(0, 5), places = (...l) => l.map(k => ({ id: five[k] })), play = (...races) => races.reduce((c, r) => score(c, places(...r)), createCup({ car: five[0], difficulty: 1, laps: 3, rivals: five.slice(1) }));
  const table = c => standings(c).map(r => five.indexOf(r.id) + ":" + r.total).join(" ");
  ok("cup: points add up and the most points win", table(play([1, 0, 2, 3, 4], [0, 1, 2, 3, 4], [0, 2, 1, 3, 4])) === "0:68 1:58 2:48 3:36 4:30", table(play([1, 0, 2, 3, 4], [0, 1, 2, 3, 4], [0, 2, 1, 3, 4])));
  const tie = play([0, 1, 2, 3, 4], [1, 0, 2, 3, 4]); ok("cup: with equal points and equal places the latest race decides", standings(tie)[0].id === five[1] && standings(tie)[0].total === standings(tie)[1].total);
  const wins = play([0, 1, 2, 3, 4], [1, 3, 2, 4, 0], [3, 1, 2, 4, 0]), s = standings(wins), at = k => s.findIndex(r => r.id === five[k]); ok("cup: with equal points a win beats three third places", s[at(0)].total === 45 && s[at(2)].total === 45 && at(0) === at(2) - 1 && s.every((r, i) => r.position === i + 1), table(wins));
  const whole = play([0, 1, 2, 3, 4], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4]); ok("cup: ends after three races, and a fourth doesn't count", over(whole) && round(whole) === 3 && score(whole, places(1, 0, 2, 3, 4)) === whole && !over(tie));
  ok("cup: Le Mans takes a third of the laps", ROUNDS.every(id => getTrack(id).id === id) && [1, 3, 5].map(laps => [0, 1, 2].map(n => lapsAt({ laps }, n)).join("")).join() === "111,331,552");
  const text = JSON.stringify(tie), bent = f => { const c = JSON.parse(text); f(c); return JSON.stringify(c); };
  ok("cup: comes back from storage, and damaged ones are dropped", JSON.stringify(restore(text, CARS)) === text && [null, "", "{", "[]", "7", bent(c => { c.v = 2; }), bent(c => { c.field[1] = "gone"; }), bent(c => { c.places[0].pop(); }), bent(c => { c.places[0][0] = c.places[0][1]; }), bent(c => { c.laps = 9; }), bent(c => { c.car = five[1]; })].every(t => restore(t, CARS) === null));
  const r = createRace({ track: getTrack("monza"), playerId: five[2], rivals: [five[4], five[0]], seed: 9 }); ok("cup: a race can be given its rivals", r.cars.map(c => c.id).sort().join() === [five[0], five[2], five[4]].sort().join() && r.player.id === five[2]);
}
// ── the Murcielago growls: a good part of its sound lies below the firing note, at every speed of the engine ──
{
  const e = ENGINES.murcielago, share = REF.map(rpm => { const x = engineLoop(e, rpm), n = x.length; let low = 0, all = 0; for (let h = 1; h <= 60; h++) { let a = 0, b = 0; const w = 2 * Math.PI * h * 8 / n; for (let i = 0; i < n; i++) { a += x[i] * Math.cos(w * i); b += x[i] * Math.sin(w * i); } const p = a * a + b * b; all += p; if (h % e.cyl) low += p; } return low / all; });
  ok("the Murcielago's V12 is more than one whining note", share.every(v => v > .4 && v < .75), share.map(v => (v * 100).toFixed(0) + "%").join(" ") + " beside the firing note");
}
// ── Le Mans, with and without the chicanes on the Mulsanne Straight ──
{
  const A = getTrack("lemans"), B = getTrack("lemans-straight"), name = T => T.corners.map(c => c.name).join();
  ok("Le Mans is 13.6 km; the version without chicanes only lacks those two corners", Math.abs(A.length - 13626) < 40 && A.length - B.length > 40 && A.length - B.length < 90 && name(A).replace("First Chicane,Second Chicane,", "") === name(B), `${A.length.toFixed(0)} and ${B.length.toFixed(0)} m`);
  let far = 0; for (let i = 0; i < B.n; i++) { const s = i * B.step; if (s < 3850 || s > 6300) { const q = A.locate(B.x[i], B.z[i], null); far = Math.max(far, Math.abs(q.d)); } }
  ok("both versions are the same road everywhere else", far < .3, `at most ${(far * 100).toFixed(0)} cm apart`);
  let close = 1e9; for (let i = 0; i < A.n; i += 4) for (let j = i + 60; j < A.n; j += 4) if (A.n - (j - i) > 60) close = Math.min(close, Math.hypot(A.x[i] - A.x[j], A.z[i] - A.z[j]) - Math.max(A.wallR[i], A.wallL[i]) - Math.max(A.wallR[j], A.wallL[j]));
  ok("no two parts of the lap share ground", close > 5, `${f1(close)} m between barriers`);
  const lap = L => by(c => { let top = 0; const r = solo(c.id, .95, 2, (_, p) => { top = Math.max(top, p.speed); }, L); return { ...r, top }; }), a = lap(A), b = lap(B), show = r => CARS.map(c => `${c.id} ${f1(r[c.id].times[0])}`).join(" ");
  ok("Le Mans: clean AI laps in every car", CARS.every(c => [a, b].every(r => r[c.id].times.length === 2 && r[c.id].off < 2 && !r[c.id].hits)), show(a) + " | " + show(b));
  ok("without chicanes every car is faster, and the One:1 passes 400 km/h", CARS.every(c => b[c.id].times[0] < a[c.id].times[0] - 8 && b[c.id].top > a[c.id].top) && b.one1.top * 3.6 > 400, CARS.map(c => (b[c.id].top * 3.6).toFixed(0)).join(" "));
  for (const track of ["lemans", "lemans-straight"]) { const r = runRace({ playerId: "murcielago", difficulty: 1, seed: 2, laps: 1, track, maxT: 330 }); ok(`${track}: a five-car race runs to the end`, r.done && !r.nan && !r.over && r.stuck < 5 && r.real.length === 5, `place ${r.pos}, ${f1(r.res[0].time)} s, ${r.hits} touches, longest stop ${f1(r.stuck)} s`); }
  const r = createRace({ track: B, playerId: "one1", mode: "trial", laps: 2, seed: 1 }), rec = createRecorder(), bot = phoneBot(B, prng(5)); for (let t = 0; t < 330 && !rec.lap; t += DT) { r.step(DT, bot(r.player, DT)); rec.step(r.player); r.events.length = 0; }
  const text = JSON.stringify(rec.lap || 0), g = rec.lap && createReplay(JSON.parse(text)); ok("the ghost of a whole lap of Le Mans is kept, at 430 km/h too", !!g && g.at(60) && g.at(rec.lap.time) && text.length < 24e3, `${rec.lap ? f1(rec.lap.time) : "no lap"} s, ${(text.length / 1024).toFixed(1)} KB`);
}
// ── laps, wrong way, jump start, reset ──
{
  const r = createRace({ track: T, playerId: "p1gtr", laps: 2, seed: 3 }), p = r.player, z = p.x; for (let t = 0; t < 3; t += DT) r.step(DT, { throttle: 1, steer: 1 }); ok("no jump start", p.x === z && r.phase === "countdown"); while (r.phase !== "racing") r.step(DT, {});
  r.cars.filter(c => c !== p).forEach((c, i) => { T.at(2700 + i * 40, 0, c.track); c.x = c.track.x; c.z = c.track.z; c.h = c.track.h; T.locate(c.x, c.z, null, c.track); });   // rivals out of the way
  const put = (s, dir, v) => { T.at(s, 0, p.track); p.x = p.track.x; p.z = p.track.z; p.h = p.track.h + (dir < 0 ? Math.PI : 0); p.vx = Math.cos(p.h) * v; p.vz = -Math.sin(p.h) * v; p.speed = v; p.yawRate = 0; T.locate(p.x, p.z, null, p.track); }, ev = [];
  const run = sec => { for (let t = 0; t < sec; t += DT) { r.step(DT, {}); ev.push(...r.events); r.events.length = 0; } };
  put(T.length - 5, 1, 40); run(1); const s1 = p.sim.dist > 0; put(30, -1, 40); run(1.5); const wrong = p.wrongWay, back = p.sim.dist < 0; put(T.length - 40, 1, 40); run(1.5); ok("crossing back and forth counts no lap", s1 && back && p.lap === 1 && !ev.some(e => e.type === "lap" && e.car === p)); ok("wrong way seen and cleared", wrong && !p.wrongWay && ev.filter(e => e.type === "wrongway").length === 2);
  p.h += 2; p.vx = p.vz = 0; r.resetCar(p); ok("reset puts the car on the road, facing forward", Math.abs(p.track.d) < 6 && Math.abs(p.h - p.track.h) < .1);
}
// Both cars cross in one step. Swap the grid, then swap the winner.
for (const grid of [0, 4]) for (const playerWins of [true, false]) {
  const r = createRace({ track: T, playerId: "one1", laps: 1, grid, seed: 7 });
  while (r.phase !== "racing") r.step(DT);
  r.time = 100; r.events.length = 0;
  const rival = r.cars.find(c => !c.isPlayer);
  const expected = playerWins ? [r.player, rival] : [rival, r.player];
  expected.forEach((c, i) => {
    const p = T.at(i ? -.4 : -.1, i ? -3 : 3);
    Object.assign(c, { x: p.x, z: p.z, h: p.h, speed: 60, vx: 60 * Math.cos(p.h), vz: -60 * Math.sin(p.h), gear: 4 });
    T.locate(c.x, c.z, null, c.track);
    c.sim.dist = c.sim.lastS = c.track.s;
  });
  r.step(DT);
  const finishes = r.events.filter(e => e.type === "finish"), rows = r.results();
  ok(`photo finish, grid ${grid + 1}, player ${playerWins ? "wins" : "second"}`,
    finishes.length === 2 && Math.abs(rows[1].gap - .005) < .0001 &&
    expected.every((c, i) => finishes[i].car === c && finishes[i].position === i + 1 &&
      c.position === i + 1 && r.order[i] === c && rows[i].id === c.id && rows[i].position === i + 1));
}
// ── trial ──
{ const r = createRace({ track: T, playerId: "gt3rs", mode: "trial", laps: 2, seed: 1 }), bot = phoneBot(T, prng(5)), laps = []; for (let t = 0; t < 260 && r.phase !== "finished"; t += DT) { r.step(DT, bot(r.player, DT)); for (const e of r.events) if (e.type === "lap") laps.push(e.time); r.events.length = 0; } ok("trial: flying start, two timed laps, alone", r.cars.length === 1 && laps.length === 2 && r.phase === "finished", laps.map(f1).join(" ")); }
// ── cutting the chicanes flat out must not pay ──
{ const r = createRace({ track: T, playerId: "one1", mode: "trial", laps: 2, seed: 1 }), c = r.player, p = {}; let t1 = 0, t0 = 0; for (let t = 0; t < 60 && !t1; t += DT) { const u = Math.max(c.speed, 5), s = c.track.s; T.at(s > 560 && s < 720 ? 740 : s + 8 + u * .5, 0, p); const a = Math.atan2(-c.vz, c.vx) + Math.atan2(p.z - c.z, p.x - c.x); r.step(DT, { steer: Math.max(-1, Math.min(1, Math.atan2(Math.sin(a), Math.cos(a)) * 6)), brake: s > 520 && s < 600 && u > 45 ? 1 : 0 }); if (r.time > 1 && !t0 && s > 400 && s < 420) t0 = r.time; if (t0 && s > 900 && s < 920) t1 = r.time; }
  const q = createRace({ track: T, playerId: "one1", mode: "trial", laps: 2, seed: 1 }); q.player.finished = true; q.drivers[0].level = { pace: .95, throttle: 1, err: 0, spread: 0 }; let a0 = 0, a1 = 0; for (let t = 0; t < 60 && !a1; t += DT) { q.step(DT); const s = q.player.track.s; if (q.time > 1 && !a0 && s > 400 && s < 420) a0 = q.time; if (a0 && s > 900 && s < 920) a1 = q.time; }
  ok("straight-lining the first chicane is no faster", !t1 || t1 - t0 > a1 - a0, `cut ${t1 ? f1(t1 - t0) : "stuck"} s, driven ${f1(a1 - a0)} s`); }
// ── races ──
{
  const pos = [[], [], []], done = []; let nan = 0, stuck = 0, over = 0, chic = 1e9, gap = 0, est = 0, estN = 0, lapMax = 0;
  for (const difficulty of [0, 1, 2]) for (let seed = 1; seed <= 10; seed++) {
    const r = runRace({ playerId: CARS[seed % 5].id, difficulty, seed, laps: 2, dt: seed === 10 ? 1 / 60 : DT }); pos[difficulty].push(r.pos); done.push(r.done); nan += r.nan; stuck = Math.max(stuck, r.stuck); over += r.over; chic = Math.min(chic, ...(r.chicane || [0])); gap = Math.max(gap, r.res[4].gap); lapMax = Math.max(lapMax, r.res[4].bestLap);
    for (const a of r.res) if (!a.finished) { const b = r.real.find(x => x.id === a.id); if (b.finished) { est += Math.abs(a.time - b.time); estN++; } }
  }
  const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
  ok("30 races with the phone bot: all finish, no NaN, nobody outside the walls", done.every(Boolean) && !nan && !over); ok("nobody stuck over 5 s", stuck < 5, `longest ${f1(stuck)} s`); ok("everyone through the first chicane on lap 1", chic > 720, `last car at ${chic} m after 26 s`);
  ok("difficulty changes the result", mean(pos[0]) < mean(pos[1]) && mean(pos[1]) < mean(pos[2]), `mean place ${pos.map(p => f1(mean(p))).join(" / ")}  [${pos.map(p => p.join("")).join(" ")}]`); ok("field stays together", gap < 60, `largest gap to the winner ${f1(gap)} s over 2 laps`); ok("estimated finish times are sensible", !estN || est / estN < 4, `mean error ${f1(est / estN)} s over ${estN}`);
}
{ const mid = []; for (let seed = 1; seed <= 6; seed++) { const r = runRace({ playerId: CARS[seed % 5].id, difficulty: 0, seed, laps: 2, bot0: { care: .7, noise: .2, delay: .14, lineUse: .5 } }); mid.push([r.pos, r.res.find(x => x.isPlayer).bestLap]); } ok("a so-so driver can win on easy", mid.some(s => s[0] === 1), mid.map(s => `P${s[0]} ${f1(s[1])}`).join(", ")); }
{ const slow = []; for (let seed = 1; seed <= 5; seed++) { const r = runRace({ playerId: CARS[seed % 5].id, difficulty: 0, seed, laps: 2, bot0: { care: .6, noise: .3, delay: .18, lineUse: .3 } }); slow.push([r.pos, r.res.find(x => x.isPlayer).bestLap]); } ok("a very clumsy beginner still gets round", slow.every(s => s[1] > 0 && s[1] < 175), slow.map(s => `P${s[0]} ${f1(s[1])}`).join(", ")); }
for (const [name, assists, dt] of [["steering help off", { steerHelp: false }, DT], ["60 steps a second", {}, 1 / 60]]) {
  const r = createRace({ track: T, playerId: "murcielago", mode: "trial", laps: 1, seed: 4, assists }), bot = phoneBot(T, prng(4), assists.steerHelp === false ? { gain: 1, far: 1 } : {}); let worst = 0; for (let t = 0; t < 200 && r.phase !== "finished"; t += dt) { r.step(dt, bot(r.player, dt)); r.events.length = 0; worst = Math.max(worst, Math.abs(r.player.yawRate)); }
  ok(`phone bot laps with ${name}`, r.phase === "finished" && r.player.bestLap < 145, `${f1(r.player.bestLap)} s, fastest yaw ${f1(worst)} rad/s`);
}
// ── cost ──
{
  const r = createRace({ track: T, playerId: "one1", seed: 9, laps: 50 }), raw = { steer: 0, throttle: 0, brake: 0, handbrake: 0 }, bot = phoneBot(T, prng(1)); for (let i = 0; i < 12000; i++) { r.step(DT, bot(r.player, DT, r.cars)); r.events.length = 0; }
  globalThis.gc?.(); const m0 = process.memoryUsage().heapUsed, t0 = performance.now(); let n = 24000; for (let i = 0; i < n; i++) { raw.steer = r.player.track.d * -.05; r.step(DT, raw); r.events.length = 0; }
  const ms = (performance.now() - t0) / n, bytes = (process.memoryUsage().heapUsed - m0) / n; ok("step() under 0.15 ms for five cars", ms < .15, `${(ms * 1000).toFixed(1)} µs, heap growth ${bytes.toFixed(0)} bytes per step`);
}
// ── camera ──
{
  const cam = { position: { x: 0, y: 0, z: 0, set(x, y, z) { this.x = x; this.y = y; this.z = z; } }, rotation: {}, up: { set(x, y, z) { this.x = x; this.y = y; this.z = z; } }, fov: 60, t: [0, 0, 0], lookAt(x, y, z) { this.t = [x, y, z]; }, updateProjectionMatrix() {}, rotateZ() {} };
  for (const aspect of [.46, 2.16]) for (const mode of ["chase", "far", "driver"]) {
    const r = createRace({ track: T, playerId: "murcielago", seed: 2, laps: 2 }), rig = createCameraRig(cam), bot = phoneBot(T, prng(3)); rig.mode = mode; rig.snap(r.player); let near = 99, low = 99, jump = 0, view = 0, tallV = 0, px = 0, pz = 0, first = true, fov = [999, 0];
    for (let i = 0; i < 60 * 45; i++) {
      const c = r.player; r.step(DT, bot(c, DT, r.cars)); r.step(DT, bot(c, DT, r.cars)); r.events.length = 0; rig.update(c, 1 / 60, { look: 0, aspect }); const p = cam.position;
      const dx = p.x - c.x, dz = p.z - c.z, along = dx * Math.cos(c.h) - dz * Math.sin(c.h), across = dx * Math.sin(c.h) + dz * Math.cos(c.h); if (mode !== "driver") near = Math.min(near, Math.max(Math.abs(along) - 2.35, Math.abs(across) - 1.03)); low = Math.min(low, p.y); fov = [Math.min(fov[0], cam.fov), Math.max(fov[1], cam.fov)];
      if (!first) jump = Math.max(jump, Math.hypot(p.x - px - c.vx / 60, p.z - pz - c.vz / 60)); px = p.x; pz = p.z; first = false;
      if (mode !== "driver") {                                                        // project the body's corners: how much of the picture's half width and half height they reach
        let fx = cam.t[0] - p.x, fy = cam.t[1] - p.y, fz = cam.t[2] - p.z; const L = Math.hypot(fx, fy, fz); fx /= L; fy /= L; fz /= L; const q = Math.hypot(fx, fz), rx = -fz / q, rz = fx / q, ux = -fy * fx / q, uy = q, uz = -fy * fz / q, tan = Math.tan(cam.fov / 114.6);
        for (const a of [-2.35, 2.35]) for (const b of [-1.03, 1.03]) for (const y of [0, 1.1]) { const X = c.x + a * Math.cos(c.h) + b * Math.sin(c.h) - p.x, Z = c.z - a * Math.sin(c.h) + b * Math.cos(c.h) - p.z, Y = y - p.y, d = X * fx + Y * fy + Z * fz; view = Math.max(view, d < .3 ? 9 : Math.abs(X * rx + Z * rz) / d / tan / aspect); tallV = Math.max(tallV, d < .3 ? 9 : Math.abs(X * ux + Y * uy + Z * uz) / d / tan); }
      }
    }
    ok(`camera ${mode} ${aspect < 1 ? "portrait" : "landscape"}`, near > .5 && low > .7 && jump < .6 && view < .98 && tallV < 1.02 && fov.every(Number.isFinite), `nearest ${f1(near)} m, height ${f1(low)}, jump ${jump.toFixed(2)} m, car reaches ${(view * 100).toFixed(0)} % of the half width, ${(tallV * 100).toFixed(0)} % of the half height, fov ${fov.map(v => v.toFixed(0)).join("-")}`);
  }
}
// ── the grandstand models (tools/blender/grandstand.py and tribune.py): sound data, inside their plot, cheap enough for a phone ──
{
  globalThis.window = {};                               // the builder needs no THREE, only somewhere for scenery-kit.js to look
  const { buildStand } = await import("../../js/scenery-stand.js"), { PERSON, PERSON_LO } = await import("../../js/models/grandstand.js");
  const whole = (list, count) => list.length % 3 === 0 && list.every(i => Number.isInteger(i) && i >= 0 && i < count);
  ok("spectator indexes are in range", [PERSON, PERSON_LO].every(p => whole(p.i, p.v.length / 7)));
  for (const [name, id, kind, deep, tall, kb, spans, most, light] of [
    ["grandstand", "grandstand", "main", 1360, 1400, 60, [[-170, -20], [0, 160]], 40000, 20000],
    ["open stands", "tribune", "open", 1170, 780, 40, [[-330, -190], [548, 612], [1868, 1935], [3585, 3650], [4990, 5090], [5102, 5170]], 50000, 25000]]) {
    const file = new URL(`../../js/models/${id}.js`, import.meta.url), M = await import(file), stride = 8 + (M.SUNS?.length || 1), n = M.V.length / stride;
    ok(`${name}: indexes are in range`, Number.isInteger(n) && Object.values(M.PARTS).every(p => whole(p, n)) && M.SEATS.length % (stride - 4) === 0 && M.V.every((v, k) => Number.isInteger(v) && (k % stride !== 6 || v >= 0 && v < M.PALETTE.length)));
    const out = Object.entries(M.PARTS).flatMap(([part, p]) => p.filter(i => { const [x, y, z] = M.V.slice(i * stride, i * stride + 3); return x < -20 || x > 1020 || y < 340 || y > deep || z < 0 || z > tall + (part === "flag" ? 200 : 0); }));
    ok(`${name}: stays on its plot, 3.4 to ${deep / 100} m deep, ${tall / 100} m high`, !out.length, `${out.length} corners outside`);
    ok(`${name}: data under ${kb} KB`, statSync(file).size < kb * 1024, `${(statSync(file).size / 1024).toFixed(1)} KB`);
    const tris = hi => { const B = { p: 0, bad: 0, i: [], get n() { return this.p; }, v(x, y, z, c) { if (![x, y, z, ...c].every(Number.isFinite)) this.bad++; return this.p++; } }; for (const [a, b] of spans) buildStand({ a, b, side: -1, base: 16, hi, world: (s, d) => [s, 0, d], chunkAt: () => ({ solid: B }), shirts: ["#b5141b", "#d8d4ca"], seed: a, kind }); return B.bad ? Infinity : B.i.length / 3; };
    const q1 = tris(true), q0 = tris(false);
    ok(`${name}: within ${most} triangles, ${light} on light graphics`, q1 <= most && q0 <= light, `${q1} and ${q0}`);
  }
  delete globalThis.window;
}
// ── sculpted car models (tools/blender/one1.py and the other recipes, packed by carpack.py): checked once the file is there ──
const detailed = readdirSync(new URL("../../js/models/pc/", import.meta.url)).filter(f => f.endsWith(".js")).map(f => "pc/" + f.slice(0, -3));      // the PC version's own models
for (const id of ["one1", "murcielago", "p1gtr", "amggt", "gt3rs", ...detailed]) {
  const [full, light, size] = id.startsWith("pc/") ? [100000, 22000, 900] : [62000, 18000, 700];
  const high = { amggt: 1.36, gt3rs: 1.33, gt500: 1.38, subaru: 1.48 }[id.replace("pc/", "")] || 1.3;      // real heights: the AMG 1.354 m, the 911 with its wing 1.322 m, the GT500 1.38 m, the WRX STI 1.475 m. A taller car gets its own real height here
  const spare = id.startsWith("pc/") ? .10 : .02;                                     // how far a bumper may pass L / 2: Ultra counts 12 cm past it as car (js/pc/render.js)
  const file = new URL(`../../js/models/${id}.js`, import.meta.url); if (!existsSync(file)) continue;
  const { CAR, DATA } = await import(file), buf = gunzipSync(Buffer.from(DATA, "base64")), tris = { hi: 0, lo: 0 }, lo = [0, 0, 0], hi = [0, 0, 0]; let mirrors = 0, badIndex = 0, badNormal = 0, noMat = 0;
  for (const q of CAR.parts) {
    const pos = i => buf.readInt16LE(q.o + i * 2) / 10000, nAt = q.o + (q.v * 6 + 3 & ~3), iAt = nAt + q.v * 4, hub = q.at === "wf" ? CAR.hubs.f : q.at === "wr" ? CAR.hubs.r : [0, 0, 0];
    if (!CAR.mats[q.n]) noMat++;
    tris[q.lod] += q.i / 3 * (q.sym || q.at !== "body" ? 2 : 1);
    for (let k = 0; k < q.i; k++) if ((q.w === 2 ? buf.readUInt16LE(iAt + k * 2) : buf.readUInt32LE(iAt + k * 4)) >= q.v) badIndex++;
    for (let v = 0; v < q.v; v++) {
      if (Math.abs(Math.hypot(buf.readInt8(nAt + v * 4), buf.readInt8(nAt + v * 4 + 1), buf.readInt8(nAt + v * 4 + 2)) / 127 - 1) > 0.02) badNormal++;
      const x = hub[0] + pos(v * 3), y = hub[1] + pos(v * 3 + 1), z = hub[2] + pos(v * 3 + 2);                        // wheels sit on their hubs
      const mirror = q.at === "body" && y > .6 && x > 0 && x < 1.3 && Math.abs(z) > CAR.W / 2 + .02; if (mirror) mirrors = Math.max(mirrors, Math.abs(z));       // the width is measured without the door mirrors, whatever they are made of
      for (const [k, c] of [x, y, mirror ? 0 : Math.abs(z)].entries())
        { lo[k] = Math.min(lo[k], c); hi[k] = Math.max(hi[k], c); }
      if (q.sym && z < 0) badIndex++;                                                                                  // a mirrored part stores only its right half
    }
  }
  ok(`${id} model: indices in range, a material for every part`, CAR.parts.length > 0 && !badIndex && !noMat, `${badIndex} bad, ${noMat} without a material`);
  ok(`${id} model: normals are unit length`, !badNormal, `${badNormal} are not`);
  ok(`${id} model: inside its length and width, on the road, under ${high.toFixed(2)} m`, -lo[0] <= CAR.L / 2 + spare && hi[0] <= CAR.L / 2 + spare && hi[0] - lo[0] <= CAR.L * 1.02 && hi[2] <= CAR.W / 2 + .02 && mirrors <= CAR.W / 2 + .2 && lo[1] >= -.001 && hi[1] <= high, `x ${lo[0].toFixed(2)} to ${hi[0].toFixed(2)}, y ${lo[1].toFixed(3)} to ${hi[1].toFixed(2)}, half width ${hi[2].toFixed(2)}${mirrors ? `, mirrors ${mirrors.toFixed(2)}` : ""}`);
  ok(`${id} model within its triangles: ${full} full, ${light} light`, tris.hi > 0 && tris.lo > 0 && tris.hi <= full && tris.lo <= light, `${tris.hi} and ${tris.lo}`);
  ok(`${id} model under ${size} KB`, statSync(file).size <= size * 1024, `${(statSync(file).size / 1024).toFixed(1)} KB`);
}
// ── the PC version's own cars join last, so that everything above ran with the phone's five ──
{
  const { MORE } = await import("../../js/pc/cars.js"), five = CARS.length, ids = new Set(CARS.map(c => c.id));
  ok("a phone has five cars, none of them from the PC version", five === 5 && MORE.every(m => !ids.has(m.spec.id)));
  for (const { spec: c, engine, record, cabin, trim } of MORE) {
    const s = straight(c), b = braking(c, 100), g = v => cornering(c, v).g, h = slideTest(c);
    ok(`${c.id} has everything a car needs`, !!(record && cabin && trim && c.blurb && c.facts.est.every(k => k in c.facts)) && Object.keys(CARS[0].phys).every(k => k in c.phys) && Object.keys(CARS[0].bars).every(k => c.bars[k] >= 0 && c.bars[k] <= 1) && ["cyl", "redline", "burble", "roll", "grit", "drive", "turbo"].every(k => Number.isFinite(engine[k])) && engine.formants.length === 3);
    ok(`${c.id} reaches its real top speed`, Math.abs(s.top - c.facts.top_kmh) < 8, `${f1(s.top)} of ${c.facts.top_kmh} km/h`);
    if (c.id === "p963") ok(`${c.id} drives like a prototype: 330 km/h, the best brakes, more grip at speed than any other car`, Math.abs(s.top - 330) < 8 && b < Math.min(...Object.values(B)) && g(150) > Math.max(...Object.values(C)) && g(250) > 1.6 * g(80), `${f1(s.top)} km/h, ${f1(b)} m, ${g(80).toFixed(2)} / ${g(150).toFixed(2)} / ${g(250).toFixed(2)} g`);
    ok(`${c.id} handbrake slide holds 2 s and recovers`, h.max > 15 && h.max < 60 && h.held > 1.6 && h.tRec > 0 && h.tRec < 1.6 && h.peakAfter < 6, `max ${f1(h.max)}°`);
    let worst = 0; const car = onPad(c, 200 / 3.6); for (let t = 0; t < 6; t += DT) { drive(car, { steer: Math.sin(t * 7) > 0 ? 1 : -1, throttle: .6 }); worst = Math.max(worst, Math.abs(car.sim.side / Math.max(car.speed, 5))); } ok(`${c.id} survives thumb flicks at 200 km/h`, worst < .5, `slip up to ${(worst * 57).toFixed(0)}°`);
    CARS.push(c);
  }
  const { CLASSES } = await import("../../js/cars.js"), lap = by(c => solo(c.id, .95, 1)), t = id => lap[id].times[0], done = []; let bads = 0, stuck = 0;
  ok("963 is the fastest car round Monza, about 2 s ahead of the One:1, without touching a wall", CARS.slice(0, five).every(c => t(c.id) - t("p963") > 1.5) && t("one1") - t("p963") < 2.5 && lap.p963.off < .5 && !lap.p963.hits, CARS.map(c => `${c.id} ${f1(t(c.id))}`).join(" "));
  // ── classes: cars that are really close to each other on the track, and a race that keeps to one class ──
  let before = 0;
  for (const [k, name] of CLASSES) {
    const all = CARS.filter(c => c.cls === k), laps = all.map(c => t(c.id)), mean = laps.reduce((a, b) => a + b, 0) / all.length, fast = Math.min(...laps), slow = Math.max(...laps);
    ok(`${name} class: at least five cars, laps of Monza within 5 %, slower than the class above`, all.length >= 5 && slow / fast < 1.05 && mean > before + 2, `${fast.toFixed(1)} to ${slow.toFixed(1)} s: ${all.map(c => c.id).join(" ")}`); before = mean;
    ok(`${name} class: nobody leaves the road on a clean lap`, all.every(c => lap[c.id].off < .5 && !lap[c.id].hits));
    const r = runRace({ playerId: all[1].id, difficulty: 1, seed: 11, laps: 1, rivals: "class" });
    ok(`${name} class race: only its own cars, everyone finishes, nobody stuck`, r.done && r.res.length === Math.min(all.length, FIELD) && r.res.every(q => all.some(c => c.id === q.id)) && !r.nan && !r.over && r.stuck < 5, `longest stop ${f1(r.stuck)} s`);
  }
  ok("every car has a class", CARS.every(c => CLASSES.some(k => k[0] === c.cls)));
  for (let seed = 1; seed <= 6; seed++) { const r = runRace({ playerId: seed % 2 ? "p963" : CARS[seed % 5].id, difficulty: seed % 3, seed, laps: 2 }); done.push(r.done && r.res.length === Math.min(CARS.length, FIELD)); bads += r.nan + r.over; stuck = Math.max(stuck, r.stuck); }
  ok("six races with a full grid: everyone finishes, nobody stuck or outside the walls", done.every(Boolean) && !bads && stuck < 5, `longest stop ${f1(stuck)} s`);

  // ── room for more: with 40 cars in the game, a race still has a full grid and no more, and everybody gets a turn ──
  while (CARS.length < 40) CARS.push({ ...CARS[CARS.length % five], id: "spare" + CARS.length });
  const met = new Set(), grids = []; for (let seed = 1; seed <= 60; seed++) { const me = CARS[seed % 40].id, r = createRace({ track: T, playerId: me, seed }), g = r.cars.map(c => c.id); g.forEach(i => met.add(i)); grids.push(g.length === FIELD && new Set(g).size === FIELD && r.player.id === me && g.includes(me)); }
  const who = seed => createRace({ track: T, playerId: "one1", seed }).cars.map(c => c.id).join(), r = runRace({ playerId: "spare30", seed: 3, laps: 1 });
  ok("40 cars in the game: six on the grid, others next time, all of them get a turn", grids.every(Boolean) && met.size === 40 && who(5) === who(5) && who(5) !== who(6) && r.done && r.res.length === FIELD && !r.nan, `${met.size} cars seen in ${grids.length} races`);
}
console.log(bad ? `\n${bad} FAILED` : "\nall passed"); process.exit(bad ? 1 : 0);
