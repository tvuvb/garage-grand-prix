// The race: grid, countdown, laps, order, slipstream, contact, results. No three.js; runs in Node.
import { wrapAngle } from "./track.js";
import { CARS, carById } from "./cars.js";
import { createCar, stepCar, assist, body, collideWall, collidePair, prepare } from "./physics.js";
import { createDriver, driveAI, speedProfile, racingLine, LEVELS } from "./ai.js";
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export const GRID = { first: 8, gap: 8, side: 2.7 };          // metres: pole behind the line, stagger per place, offset from the centre (pole on the left)
export const prng = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const FIELD = 6;                                       // cars in a race, the player's included, however many the game has
const LUCK = .045;                                            // qualifying luck: up to this share of a lap, either way
const PRESS = 5, SLIP = .9, SLIPT = 3;                        // seconds held up before the car in front makes a mistake, its pace while it lasts, seconds
const IDLE = { steer: 0, throttle: 0, brake: 0, handbrake: 0 };

// everyone else (or everyone else in the player's class), and a different handful each race when that is more than fits on the grid
export function pickRivals(playerId, seed, sameClass) {
  const me = carById(playerId), all = CARS.filter(c => c !== me && (!sameClass || c.cls === me.cls)), draw = prng(seed ^ 0x2F6E2B1);
  while (all.length > FIELD - 1) all.splice(Math.floor(draw() * all.length), 1);
  return all;
}

export function createRace({ track: T, playerId = CARS[0].id, laps = 3, mode = "race", difficulty = 1, assists = {}, rivals = "all", seed = (Math.random() * 1e9) | 0, grid } = {}) {
  const rnd = prng(seed), trial = mode === "trial", aids = { autoThrottle: true, steerHelp: true, ...assists }, level = LEVELS[clamp(difficulty | 0, 0, 2)], AIDE = { go: true };
  const player = createCar(carById(playerId), true), others = trial ? [] : (Array.isArray(rivals) ? rivals.map(carById) : pickRivals(playerId, seed, rivals === "class")).map(c => createCar(c, false));
  // Qualifying: rivals line up by how quick their car is on this circuit, plus a bit of luck, and whoever qualified well is also on form in the race.
  const quali = new Map(others.map(c => [c, speedProfile(T, c.spec).time * (1 + (rnd() - .5) * 2 * LUCK)])); others.sort((a, b) => quali.get(a) - quali.get(b));
  const slot = grid == null ? others.length : clamp(grid, 0, others.length), cars = others.slice(); cars.splice(slot, 0, player);          // cars[] keeps grid order
  const drivers = cars.map(c => c.isPlayer ? createDriver(c, T, rnd, { ...LEVELS[1], pace: .9 }) : createDriver(c, T, rnd, level, level.steps[others.indexOf(c)] || 0)), order = cars.slice(), events = [], tmp = {};
  const line = racingLine(T), finishers = []; let done = 0, clock = 0;

  const put = (c, s, d, v) => {
    T.at(s, d, tmp); c.x = tmp.x; c.z = tmp.z; c.h = tmp.h; c.vx = Math.cos(c.h) * v; c.vz = -Math.sin(c.h) * v; c.speed = v; c.yawRate = 0; c.steer = c.wheelSteer = 0;
    const S = c.sim; S.side = S.ax = S.ay = S.slide = S.pv = S.rv = S.bv = S.latR = S.spinNow = S.cut = S.wallT = 0; S.reverse = false; c.pitch = c.roll = c.bump = c.slip = c.brake = c.handbrake = 0; c.drifting = false;
    c.gear = 1; while (c.gear < c.spec.phys.gears && v > c.spec.phys.tops[c.gear] * .9) c.gear++;
    T.locate(c.x, c.z, null, c.track); S.lastS = c.track.s;
  };

  const race = {
    cars, player, order, events, track: T, mode, laps, difficulty, seed, assists: aids, time: 0, countdown: trial ? 0 : 3, phase: trial ? "racing" : "grid",
    step, results, resetCar, drivers,
  };
  for (const c of cars) c.sim.lastS = 0;
  if (trial) { const F = T.flying, s = T.length - F.back; T.at(s, 0, tmp); put(player, s, line.off[tmp.i], Math.min(F.speed, player.spec.phys.top * .7)); player.sim.dist = -F.back; player.sim.running = false; }
  else cars.forEach((c, k) => { const back = GRID.first + k * GRID.gap; put(c, T.length - back, k & 1 ? GRID.side : -GRID.side, 0); c.sim.dist = -back; c.sim.running = true; c.position = k + 1; drivers[k].off = drivers[k].aim = c.track.d - line.off[c.track.i]; });
  for (const c of cars) { c.sim.lapStart = 0; c.sim.finishTime = 0; c.sim.maxDist = c.sim.dist; }
  let shown = 4, held = 0;

  function step(dt, controls) {
    const raw = controls || IDLE;
    if (race.phase === "grid") { held += dt; if (held > .4) race.phase = "countdown"; }
    else if (race.phase === "countdown") {
      const n = Math.ceil(race.countdown - 1e-9); if (n < shown && n > 0) { shown = n; events.push({ type: "count", n }); }
      race.countdown = Math.max(0, race.countdown - dt);
      if (race.countdown <= 0) { race.phase = "racing"; events.push({ type: "count", n: 0 }); }
    }
    const go = race.phase === "racing" || race.phase === "finished";
    if (!go) {                                                                    // held on the grid: engines can rev, cars cannot move
      for (const c of cars) { const th = c.isPlayer ? (aids.autoThrottle ? Math.max(raw.throttle || 0, race.countdown < 1.2 ? .7 : 0) : raw.throttle || 0) : race.countdown < 1.4 ? .7 : .1; c.throttle = th; c.rpm += (.13 + th * .6 - c.rpm) * (1 - Math.exp(-dt / .12)); body(c, dt, 0, 0, 0); }
      return;
    }
    if (!trial || player.sim.running) race.time += dt; clock += dt;
    if (!trial) { slipstream(dt); band(dt); }
    AIDE.go = clock > 1;
    for (let i = 0; i < cars.length; i++) {
      const c = cars[i], S = c.sim; if (S.ghost > 0) S.ghost -= dt; if (S.contact > 0) S.contact -= dt;
      if (c.isPlayer && !c.finished) assist(c, raw, dt, aids.steerHelp, aids.autoThrottle, false);
      else { const D = drivers[i], a = clock < D.react && !c.isPlayer ? IDLE : driveAI(D, cars, dt, AIDE); assist(c, a, dt, true, false, true); if (D.stuckT > 4 && c.speed < 5) { D.stuckT = 0; D.backT = 0; resetCar(c); } }
      stepCar(c, dt, T);
    }
    for (let k = 0; k < 2; k++) {                                                 // two rounds settle a pile-up; walls last so nobody is pushed through
      for (let i = 0; i < cars.length; i++) for (let j = i + 1; j < cars.length; j++) if (!(cars[i].sim.ghost > 0 || cars[j].sim.ghost > 0)) collidePair(cars[i], cars[j], dt, events);
      for (let i = 0; i < cars.length; i++) collideWall(cars[i], k ? 0 : dt, T, events);
    }
    for (let i = 0; i < cars.length; i++) progress(cars[i], dt);
    if (finishers.length) {
      // Several cars can cross in this step. Assign places only after timing them all.
      finishers.sort((a, b) => a.sim.finishTime - b.sim.finishTime || a.position - b.position);
      for (const car of finishers) {
        car.sim.place = ++done;
        events.push({ type: "finish", car, position: car.sim.place });
      }
      finishers.length = 0;
    }
    sortOrder(); wrongWay(dt);
  }

  // Slipstream: a widening wake behind each car, strongest close up.
  function slipstream(dt) {
    for (let i = 0; i < cars.length; i++) {
      const c = cars[i]; let best = 0; const cs = Math.cos(c.h), sn = Math.sin(c.h);
      if (c.speed > 28) for (let j = 0; j < cars.length; j++) {
        const o = cars[j]; if (o === c || o.speed < 24) continue;
        const dx = o.x - c.x, dz = o.z - c.z, along = dx * cs - dz * sn; if (along < 4 || along > 60) continue;
        const across = Math.abs(dx * sn + dz * cs), wide = 1.5 + along * .025, q = clamp(1.6 - across / wide, 0, 1) * clamp((60 - along) / 38, 0, 1) * clamp(Math.cos(wrapAngle(o.h - c.h)) * 4 - 3, 0, 1);
        if (q > best) best = q;
      }
      best *= clamp((c.speed - 28) / 14, 0, 1); c.draft += (best - c.draft) * (1 - Math.exp(-dt / (best > c.draft ? .3 : .55)));
    }
  }
  // Light rubber band: rivals ahead of the player ease off a touch, rivals behind find a little more: under 1 % on hard, up to 4 % on easy.
  const BAND = [[.04, .02], [.02, .012], [.008, .006]][clamp(difficulty | 0, 0, 2)];       // [ahead of the player, behind]
  function band(dt) {
    const p = player.sim.dist;
    for (let i = 0; i < cars.length; i++) { const c = cars[i]; if (c.isPlayer) continue; const lead = clamp((c.sim.dist - p) / 260, -1, 1); drivers[i].band = 1 - lead * (lead > 0 ? BAND[0] : BAND[1]); }
    // Under pressure: a rival held up by a slower rival gets its chance, because sooner or later the car in front makes a small mistake.
    for (const D of drivers) if (D.slip > 0) D.slip -= dt;
    for (let i = 0; i + 1 < order.length; i++) {
      const a = order[i], b = order[i + 1]; if (a.isPlayer || a.finished) continue; const D = drivers[cars.indexOf(a)], B = drivers[cars.indexOf(b)];
      if (D.slip > 0) { D.band *= SLIP; continue; }
      const gap = a.sim.dist - b.sim.dist, held = !b.isPlayer && gap < 22 && D.prof.time / D.form > B.prof.time / B.form * 1.004;
      D.press = held ? D.press + dt : Math.max(0, D.press - dt); if (D.press > PRESS) { D.press = 0; D.slip = SLIPT; }
    }
  }

  function progress(c, dt) {
    const S = c.sim, len = T.length; let ds = c.track.s - S.lastS; if (ds > len / 2) ds -= len; else if (ds < -len / 2) ds += len;
    if (Math.abs(ds) < 60) S.dist += ds;                                          // distance unwinds when reversing, so crossing the line backwards never counts
    S.lastS = c.track.s; if (S.dist > S.maxDist) S.maxDist = S.dist;
    if (!S.running) { if (S.dist >= 0) { S.running = true; S.lapStart = race.time = S.dist / Math.max(c.speed, 1); S.lapStart = 0; } else return; }
    if (S.dist >= c.lap * len) {
      // Interpolate along the track so even a sliding car crosses within this step.
      const fraction = ds > 0 ? clamp((S.dist - c.lap * len) / ds, 0, 1) : 0;
      const at = race.time - dt * fraction, time = at - S.lapStart, best = !c.bestLap || time < c.bestLap;
      if (!c.finished) {
        c.lastLap = time; if (best) c.bestLap = time; events.push({ type: "lap", car: c, lap: c.lap, time, best });
        if (c.lap >= laps) {
          c.finished = true; S.finishTime = at; finishers.push(c);
          if (c.isPlayer) {
            race.phase = "finished";
            const D = drivers[cars.indexOf(c)]; D.off = c.track.d - line.off[c.track.i]; D.offV = 0;
          }
        }
      }
      S.lapStart = at; c.lap++;
    }
    c.lapTime = race.time - S.lapStart;
  }

  const before = (a, b) => a.finished || b.finished ? (a.finished && b.finished ? a.sim.place < b.sim.place : a.finished) : a.sim.dist > b.sim.dist + 1.2;      // 1.2 m to take a place, so side by side does not flicker
  function sortOrder() {
    for (let i = 1; i < order.length; i++) for (let j = i; j > 0 && before(order[j], order[j - 1]); j--) {
      const a = order[j]; order[j] = order[j - 1]; order[j - 1] = a; if (!a.finished) events.push({ type: "overtake", car: a, position: j });
    }
    for (let i = 0; i < order.length; i++) order[i].position = i + 1;
  }
  function wrongWay(dt) {
    for (let i = 0; i < cars.length; i++) {
      const c = cars[i], S = c.sim, t = c.track, v = c.vx * Math.cos(t.h) - c.vz * Math.sin(t.h), bad = v < -3 && Math.cos(wrapAngle(c.h - t.h)) < -.2;
      S.wrongT = bad ? Math.min((S.wrongT || 0) + dt, 1) : Math.max((S.wrongT || 0) - dt * 2, 0);
      const on = c.wrongWay ? S.wrongT > .1 : S.wrongT > .7; if (on !== c.wrongWay) { c.wrongWay = on; if (c.isPlayer) events.push({ type: "wrongway", on }); }
    }
  }

  // Put a car back on the racing line where it was, rolling, in the nearest free gap. It cannot be hit for a moment.
  function resetCar(c) {
    // no use as a boost off the line or as a brake: at speed it costs 80 m
    if (race.phase === "grid" || race.phase === "countdown" || c.isPlayer && (clock < 3 && !trial || c.sim.ghost > 0)) return;
    const from = Math.abs(c.speed) > 15 ? 80 : 0; let s = c.track.s, back = from;
    for (; back < from + 80; back += 8) { let free = true; for (const o of cars) if (o !== c) { let g = Math.abs(o.track.s - (s - back)); g = Math.min(g, T.length - g); if (g < 8) free = false; } if (free) break; }
    const S = c.sim, d = S.dist; s -= back; T.at(s, 0, tmp); put(c, s, line.off[tmp.i], 12); S.dist = d - back; S.ghost = 2;
    const D = drivers[cars.indexOf(c)]; D.off = D.offV = 0; D.stuckT = D.backT = 0; D.limit = 999;
  }

  // Everyone's result. Cars still running get a time from the distance they have left and the pace they have shown.
  function results() {
    const total = laps * T.length, rows = order.map(c => {
      const S = c.sim; let time = S.finishTime;
      if (!c.finished) { const left = total - S.dist, typical = speedProfile(T, c.spec).time / (T.length * level.pace), shown = S.dist > 1500 ? race.time / (S.dist + 40) : typical; time = race.time + Math.max(left, 0) * (typical * .5 + shown * .5); }
      return { id: c.id, name: c.spec.name, isPlayer: c.isPlayer, position: 0, time, bestLap: c.bestLap, gap: 0, finished: c.finished };
    });
    rows.sort((a, b) => a.finished !== b.finished ? (a.finished ? -1 : 1) : a.time - b.time);
    const last = rows.filter(r => r.finished).reduce((m, r) => Math.max(m, r.time), 0);
    rows.forEach((r, i) => { if (!r.finished) r.time = Math.max(r.time, last + .3 * i); r.position = i + 1; r.gap = r.time - rows[0].time; }); return rows;
  }
  return race;
}
