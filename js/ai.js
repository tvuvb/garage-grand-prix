// Rivals. They drive through the same controls and the same car model as the player: a racing line, a speed profile worked out from
// what each car can really do, a tracking controller, and simple racecraft on top (sideways offset from the line + a speed limit).
import { wrapAngle } from "./track.js";
import { G, TUNE, prepare, sideGrip, brakeGrip, driveForce } from "./physics.js";
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, abs = Math.abs;

export const LEVELS = [                                       // easy, fair, hard
  { pace: .785, throttle: .76, err: 1.6, spread: .006, steps: [.02, .007, -.007, -.02] },
  { pace: .885, throttle: .90, err: 1, spread: .005, steps: [.018, .006, -.006, -.018] },
  { pace: .985, throttle: 1, err: .45, spread: .004, steps: [.004, -.008, -.02, -.032] },
];

// Racing line: the smoothest path that fits on the road (least bending energy), found by relaxing the track's own line.
const lines = new WeakMap(), LINE_P = 2.6;
export function racingLine(T) {
  let R = lines.get(T); if (R) return R;
  const n = T.n, sx = new Float64Array(n), cx = new Float64Array(n), d = Float64Array.from(T.line), lo = new Float64Array(n), hi = new Float64Array(n), X = new Float64Array(n), Z = new Float64Array(n), W = new Float64Array(n);
  for (let i = 0; i < n; i++) { sx[i] = Math.sin(T.h[i]); cx[i] = Math.cos(T.h[i]); lo[i] = -(T.wL[i] - 1.35); hi[i] = T.wR[i] - 1.35; }
  for (const q of [8, 4, 2, 1]) {                             // coarse steps first: they move the long bends, fine steps finish the chicanes
    const put = i => { X[i] = T.x[i] + sx[i] * d[i]; Z[i] = T.z[i] + cx[i] * d[i]; };
    const m = Math.floor(n / q) * q, w = (i, k) => (i + k * q + m) % m;
    for (let i = 0; i < n; i++) { d[i] = clamp(d[i], lo[i], hi[i]); put(i); }
    for (let it = 0; it < (q > 2 ? 400 : 180); it++) {
      // bends count by |curvature|^LINE_P, not squared: that opens the tightest part of every corner, where the time is lost
      if (it % 3 === 0) for (let i = 0; i < m; i += q) { const b = w(i, -1), e = w(i, 1), g = q * T.step; W[i] = Math.pow(Math.hypot(X[b] - 2 * X[i] + X[e], Z[b] - 2 * Z[i] + Z[e]) / (g * g) + .0012, LINE_P - 2); }
      for (let i = 0; i < m; i += q) {
        const a = w(i, -2), b = w(i, -1), e = w(i, 1), f = w(i, 2), wa = W[b], wi = W[i], wb = W[e];
        const gx = wa * (X[a] - 2 * X[b] + X[i]) - 2 * wi * (X[b] - 2 * X[i] + X[e]) + wb * (X[i] - 2 * X[e] + X[f]), gz = wa * (Z[a] - 2 * Z[b] + Z[i]) - 2 * wi * (Z[b] - 2 * Z[i] + Z[e]) + wb * (Z[i] - 2 * Z[e] + Z[f]);
        d[i] = clamp(d[i] - (gx * sx[i] + gz * cx[i]) / (wa + 4 * wi + wb) * 1.7 / (LINE_P - 1), lo[i], hi[i]); put(i);
      }
    }
    if (q > 1) for (let i = 0; i < m; i++) { const r = i % q; if (r) { const a = i - r, b = (a + q) % m; d[i] = d[a] + (d[b] - d[a]) * r / q; } }
  }
  const off = new Float64Array(n), k = new Float64Array(n), slope = new Float64Array(n);
  for (let i = 0; i < n; i++) off[i] = (d[(i + n - 1) % n] + 2 * d[i] + d[(i + 1) % n]) / 4;
  for (let i = 0; i < n; i++) { X[i] = T.x[i] + sx[i] * off[i]; Z[i] = T.z[i] + cx[i] * off[i]; }
  const raw = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const a = (i + n - 2) % n, b = (i + 2) % n, ax = X[i] - X[a], az = Z[i] - Z[a], bx = X[b] - X[i], bz = Z[b] - Z[i], cr = ax * bz - az * bx;
    raw[i] = -2 * cr / (Math.hypot(ax, az) * Math.hypot(bx, bz) * Math.hypot(ax + bx, az + bz) || 1); slope[i] = (off[(i + 1) % n] - off[(i + n - 1) % n]) / (2 * T.step);
  }
  for (let i = 0; i < n; i++) { let v = 0; for (let q = -2; q <= 2; q++) v += raw[(i + q + n) % n] * (3 - abs(q)); k[i] = v / 9; }     // + left, like T.curv
  lines.set(T, R = { off, k, slope }); return R;
}

// Most drive the tyres can pass on, m/s²: all four wheels, or only the rear with the weight that shifts back onto them.
const traction = (P, v) => P.muX * (G + P.df * v * v) * (P.front > 0 ? 1 : Math.min(1, (1 - P.wf) / (1 - P.muX * P.hl)));

// Fastest speed at every point of the line for this car: cornering limit, then what the brakes and the engine can do in between.
// ease = how much of the cornering speed and the brakes to use (the racing line on the road leaves a margin).
export function speedProfile(T, spec, ease = { corner: 1, brake: .9 }) {
  const P = prepare(spec), L = racingLine(T), n = T.n, v = new Float64Array(n), a = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const k = abs(L.k[i]) + 1e-6, mu = P.mu * TUNE.grip * .97, q = k - mu * P.df; v[i] = Math.min(P.top, q > 0 ? Math.sqrt(mu * G / q) * ease.corner : 1e3);
  }
  const rest = (u, k) => Math.sqrt(Math.max(0, 1 - Math.min(1, u * u * k / sideGrip(P, u)) ** 2));       // grip left over from cornering
  for (let lap = 0; lap < 2; lap++) for (let i = n - 1; i >= 0; i--) {
    const w = v[(i + 1) % n], dec = brakeGrip(P, w) * ease.brake * (.25 + .75 * rest(w, abs(L.k[i]))); v[i] = Math.min(v[i], Math.sqrt(w * w + 2 * dec * T.step));
  }
  for (let lap = 0; lap < 2; lap++) for (let i = 0; i < n; i++) {
    const w = v[(i + n - 1) % n], pull = Math.min(driveForce(P, w), traction(P, w)) * (.3 + .7 * rest(w, abs(L.k[i]))) - P.cd * w * w; v[(i)] = Math.min(v[i], Math.sqrt(Math.max(1, w * w + 2 * Math.max(pull, 0) * T.step)));
  }
  let time = 0; for (let i = 0; i < n; i++) { time += T.step / v[i]; a[i] = (v[(i + 1) % n] ** 2 - v[i] ** 2) / (2 * T.step); }
  return { v, a, time };
}

// step: this rival's place in the pecking order (level.steps, dealt at random each race), small, because the cars themselves differ
export function createDriver(car, T, rnd, level = LEVELS[1], step = 0) {
  return { car, T, rnd, level, line: racingLine(T), prof: speedProfile(T, car.spec), raw: { steer: 0, throttle: 0, brake: 0, handbrake: 0 },
    off: 0, offV: 0, aim: 0, limit: 999, think: rnd() * .1, pace: 1, form: 1 + step + (rnd() - .5) * 2 * level.spread, band: 1, bias: (rnd() - .5) * 1.4, react: .25 + rnd() * .25, late: 0, wob: 0, slipT: 0, corner: -1, pass: 0, passT: 0, pushT: 0, stuckT: 0, backT: 0, lineOf: 0, press: 0, slip: 0 };
}

const NEAR = { d: 0, w: 0 };
// racecraft, about 15 times a second: choose a sideways offset and a speed limit from the cars around
function plan(D, cars, dt, racing) {
  const c = D.car, T = D.T, n = T.n, t = c.track, L = D.line, u = Math.max(c.speed, 0), P = c.spec.phys;
  let straight = true; for (let q = 0; q < Math.max(18, u * .8); q += 6) if (abs(L.k[(t.i + q) % n]) > 1 / 420) { straight = false; break; }
  let tight = false; for (let q = -4; q < Math.max(10, u * .45); q += 3) if (abs(L.k[(t.i + q + n) % n]) > 1 / 130) { tight = true; break; }
  let aim = straight ? D.bias : D.bias * .25, limit = 999, side = 0, squeezeL = -99, squeezeR = 99;
  const nose = (c.spec.phys.len) / 2, room = P.wid / 2 + .35;
  let lead = null, leadGap = 1e9;
  for (let j = 0; j < cars.length; j++) {
    const o = cars[j]; if (o === c || o.sim.ghost > 0) continue;
    let gap = o.track.s - t.s; if (gap > T.length / 2) gap -= T.length; else if (gap < -T.length / 2) gap += T.length;
    if (gap < -14 || gap > 90) continue;
    const Q = o.spec.phys, body = nose + Q.len / 2, dd = o.track.d - t.d, need = (P.wid + Q.wid) / 2 + .45;
    if (gap > -body - 3 && gap < body + 1.5) {                                                         // side by side: leave a car's width
      if (dd > 0) squeezeR = Math.min(squeezeR, o.track.d - need); else squeezeL = Math.max(squeezeL, o.track.d + need);
    }
    if (gap > body * .7) {
      const vo = Math.max(o.speed, 0), clear = gap - body, open = u - vo;
      // where will I be relative to the car when I get there? only cars in my corridor limit my speed
      const inWay = abs(dd) < need - .25 || (abs(L.off[(o.track.i) % n] + D.aim - o.track.d) < need - .3 && clear > 1);
      if (inWay) { const safe = 2.2 + vo * (tight ? .07 : .045), room2 = clear - safe; limit = Math.min(limit, room2 > 0 ? Math.sqrt(vo * vo + 2 * brakeGrip(P, vo) * .55 * room2) : vo + Math.max(room2, -6) * .7); }
      if (gap < leadGap && gap < 70 && (open > -2 || gap < 25)) { leadGap = gap; lead = o; }
    }
    if (straight && gap < -body - 2.5 && gap > -14 && o.speed > u + .5 && D.pushT < 1.2 && D.passT <= 0) { D.pushT += .066; side = clamp(o.track.d - t.d, -1.3, 1.3) * .6; }   // one light defensive move
  }
  D.pushT = Math.max(0, D.pushT - .066 * .12);
  if (side) aim = t.d + side - L.off[t.i];
  if (lead) {
    const need = (P.wid + lead.spec.phys.wid) / 2 + .55, clear = leadGap - nose - lead.spec.phys.len / 2, open = u - lead.speed, soon = clear < 5 + Math.max(open, 0) * 1.3 + u * .06;
    if (soon && (!tight || D.pass) && (open > -1.5 || D.pass)) {
      // pick the side with more road, with a preference for the inside of the next corner and for staying on the chosen side
      const e = (lead.track.i + 4) % n, rr = T.wR[e] - 1.15 - (lead.track.d + need), rl = T.wL[e] - 1.15 + (lead.track.d - need);
      let k = 0; for (let q = 10; q < 130; q += 6) { k = L.k[(t.i + q) % n]; if (abs(k) > 1 / 200) break; }
      const pr = rr + (k < -1 / 200 ? 1.5 : 0) + (D.pass > 0 ? 2.5 : 0) + (t.d > lead.track.d ? 1 : -1), pl = rl + (k > 1 / 200 ? 1.5 : 0) + (D.pass < 0 ? 2.5 : 0) + (t.d < lead.track.d ? 1 : -1);
      const go = pr > pl ? (rr > -.2 ? 1 : rl > -.2 ? -1 : 0) : (rl > -.2 ? -1 : rr > -.2 ? 1 : 0);
      D.pass = go; if (go) { D.passT = 1; aim = lead.track.d + go * need - L.off[t.i]; }
    } else if (straight && clear > 6 && clear < 45) aim = lead.track.d - L.off[t.i];                    // sit in the tow
  }
  if (D.passT > 0) { D.passT -= .066; if (D.passT <= 0) D.pass = 0; }
  const l0 = L.off[(t.i + Math.round(u * .15)) % n];
  aim = clamp(l0 + aim, Math.max(squeezeL, -T.wL[t.i] + 1.3), Math.min(squeezeR, T.wR[t.i] - 1.3)) - l0;
  D.aim = aim; D.limit = limit; D.straight = straight;
}

export function driveAI(D, cars, dt, opts) {
  const c = D.car, T = D.T, n = T.n, t = c.track, L = D.line, P = c.spec.phys, S = c.sim, raw = D.raw, u = c.speed, lv = D.level;
  D.think -= dt; if (D.think <= 0) { D.think += .066; plan(D, cars, dt); }
  // small human errors, drawn once per corner: brake a touch late or early, run a little wide or tight
  const ahead = (t.i + 60) % n, inC = abs(L.k[ahead]) > 1 / 150 ? 1 : 0;
  if (inC && !D.corner) { D.late = (D.rnd() - .45) * .035 * lv.err; D.wob = (D.rnd() - .5) * 1.0 * lv.err; if (D.rnd() < .05 * lv.err) { D.late += .045; D.wob *= 1.8; } }
  if (!inC && D.corner && abs(L.k[t.i]) < 1 / 300) D.wob = D.late = 0;
  D.corner = inC || abs(L.k[t.i]) > 1 / 300 ? 1 : 0;

  // slide the offset towards the aim like a person would, not in a jump
  const want = clamp((D.aim - D.off) * 1.6, -3.2, 3.2) * clamp(u / 15, .2, 1); D.offV += clamp(want - D.offV, -7 * dt, 7 * dt); D.off += D.offV * dt;
  const i1 = (t.i + Math.max(0, Math.round(u * .05 / T.step))) % n, lim = 1.25;
  const free = L.off[t.i] + D.off + D.wob * .5, road = clamp(free, -T.wL[t.i] + lim, T.wR[t.i] - lim), e = t.d - road, drift = road === free ? L.slope[t.i] : 0, offV = road === free ? D.offV : 0;
  // sideways controller: follow the line's own bend, plus a spring and damper on the distance from it
  const th = t.h, vs = c.vx * Math.cos(th) - c.vz * Math.sin(th), vd = c.vx * Math.sin(th) + c.vz * Math.cos(th), ed = vd - drift * vs - offV, f = (t.i + Math.round(u * .09 / T.step)) % n;
  const w = u > 12 ? 2.6 : 1.8; let side = -L.k[f] * u * u - clamp(w * w * e, -9, 9) - 1.8 * w * clamp(ed, -6, 6);
  const y = clamp(side / Math.max(P.muF * TUNE.grip * (G + P.df * u * u), 1), -1, 1), x = y * (.667 + .333 * y * y);
  let steer = clamp(x / TUNE.help, -1, 1);
  if (u < 9) steer = clamp(wrapAngle(c.h - T.h[(t.i + 4) % n] - Math.atan2(clamp(e, -6, 6), 9)) * 2.2, -1, 1);          // slow: just point at the line
  // speed: the profile scaled by skill; off line the corner is tighter, so go slower
  const pace = lv.pace * D.form * D.band * (1 + D.late), away = Math.max(abs(D.off), abs(e)), vc = D.prof.v[i1] * (D.prof.v[i1] < P.top * .93 ? Math.min(pace, 1.03) * (1 - clamp(away * abs(L.k[f]) * 1.6, 0, .13)) : 1);
  let vt = Math.min(vc, D.limit); const ff = D.prof.a[i1] * pace * pace;
  const err = vt - u, cap = lv.throttle * (D.band > 1 ? Math.min(1.02, D.band + .02) : D.band);
  raw.throttle = clamp(.55 + err * .6 + Math.max(ff, 0) * .1, 0, Math.min(1, cap)); raw.brake = 0;
  if (err < -.4 || (ff < -3 && err < .8)) { raw.throttle = 0; raw.brake = clamp((ff < -3 && vt === vc ? -ff / brakeGrip(P, u) : 0) - err * .22, 0, 1); }
  // squeeze the power on while the tyres are still busy cornering
  if (raw.throttle > .3 && P.front === 0) raw.throttle = Math.max(.3, Math.min(raw.throttle, 1.05 * traction(P, u) * Math.sqrt(1 - .85 * S.latR * S.latR) / driveForce(P, u)));
  raw.steer = steer; raw.handbrake = 0;
  if (S.slide > .4 && abs(S.side) > 2.5) { raw.steer *= 1 - S.slide; raw.throttle = Math.min(raw.throttle, .3); }      // sliding: straighten up first
  // stuck: back out for a moment, and if that fails ask for a reset
  if (opts.go && u < 2 && D.limit > 3) D.stuckT += dt; else if (u > 6) D.stuckT = 0;
  if (D.stuckT > 1.4 && D.backT <= 0) { D.backT = 1.3; }
  if (D.backT > 0) { D.backT -= dt; D.stuckT += dt * .3; raw.throttle = 0; raw.brake = 1; raw.steer = -Math.sign(wrapAngle(c.h - t.h) || 1); if (D.backT <= 0) S.reverse = false; }
  return raw;
}
