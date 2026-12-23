// Car physics. No three.js, no allocation while running. All forces are per unit of mass (m/s²).
// Layers: assist() turns raw controls into wheel angle, throttle and brake (every driving aid lives here, all can be off);
// stepCar() is the car itself: a bicycle model with four-wheel surfaces, tyre slip curves, drive/brake/side grip sharing, load transfer and gears;
// collideWall() and collideCars() are contact.
import { wrapAngle } from "./track.js";
export const G = 9.81;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, abs = Math.abs;

// grip multiplier, constant drag m/s², drag per m/s, ride roughness
export const SURF = {
  road: { grip: 1, drag: 0, visc: 0, rough: 0, rank: 0 }, asphalt: { grip: .95, drag: .3, visc: .004, rough: .05, rank: 1 }, kerb: { grip: .97, drag: .1, visc: .002, rough: .55, rank: 2 },
  grass: { grip: .55, drag: 1.8, visc: .085, rough: .5, rank: 3 }, gravel: { grip: .52, drag: 1.8, visc: .18, rough: 1, rank: 4 },
};
export const TUNE = {
  grip: 1,             // all tyres, sideways
  help: 1.12,          // full thumb = this many times the peak slip angle (above 1 = a little scrub at full lock)
  steerLag: .055,      // s, smoothing of the thumb; grows with speed
  steerRate: 7,        // full-scale units per second at low speed
  exFull: .72,         // how much of the side grip circle full braking / full drive uses up (1 = real friction circle)
  autoLift: .65,       // automatic throttle: how much it lifts at full steering lock
  helpLift: .45,       // own throttle with steering help on: the same, but milder; none in a slide or on the handbrake
  slideHold: 1,        // how willingly a slide continues (scales the lost rear grip)
  tow: .34, towPush: .7,   // slipstream: drag removed, extra push m/s²
  bare: .8,            // share of the stability helps below that stays when the steering help is off (0 = simulator)
  settle: 7,           // yaw help that stops the tail swinging on quick steering
  slideDrag: 7,        // speed a slide costs, m/s² at full sideways
  slideHelp: .85,      // 0 = the driver balances slides alone, 1 = the thumb simply picks the angle
  spinCatch: 5,        // yaw help that catches the car beyond its safe slide angle
};

const COLD = .45;      // the clutch slips below this share of the revs, so first gear pulls from rest
const power = (P, rpm) => { const x = clamp((1 - rpm) * 2, 0, 1.2); return rpm > 1 ? Math.max(0, 1 - (rpm - 1) * 12) : 1 - (1 - P.low) * x * Math.sqrt(x); };
// side force share for slip angle / peak angle: smooth to 1 at the peak, then a gentle fall
const tyre = x => { const a = abs(x), y = a < 1 ? a * (1.5 - .5 * a * a) : 1 - .1 * (a - 1) / a; return x < 0 ? -y : y; };

export function prepare(spec) {      // derived constants, made once per car type
  const P = spec.phys; if (P.tops) return P;
  P.a = P.base * (1 - P.wf); P.b = P.base * P.wf;
  P.tops = [0]; const last = P.top * 1.08;                                   // top speed of each gear; the last one leaves room for a tow
  for (let g = 1; g <= P.gears; g++) { const t = (g - 1) / (P.gears - 1); P.tops.push(P.g1 * Math.pow(last / P.g1, Math.pow(t, .82))); }
  P.roll = .12; P.cd = (P.pw / P.top - P.roll) / (P.top * P.top);
  P.mu = Math.min(P.muF, P.muR); P.lock = .62;
  return P;
}
export const sideGrip = (P, v) => P.mu * TUNE.grip * (G + P.df * v * v);     // steady cornering limit, m/s²
export const brakeGrip = (P, v) => P.brk * (G + P.df * v * v) + P.cd * v * v;
export const driveForce = (P, v) => { let b = 0; for (let g = 1; g <= P.gears; g++) { const r = Math.max(v / P.tops[g], COLD); b = Math.max(b, P.pw * power(P, r) / (P.tops[g] * r)); } return b; };

export function createCar(spec, isPlayer) {
  prepare(spec);
  return { id: spec.id, spec, isPlayer, x: 0, z: 0, h: 0, vx: 0, vz: 0, speed: 0, yawRate: 0, steer: 0, wheelSteer: 0, wheelSpin: 0, throttle: 0, brake: 0, handbrake: 0,
    gear: 1, rpm: .12, slip: 0, drifting: false, draft: 0, surface: "road", pitch: 0, roll: 0, bump: 0, track: { i: 0, s: 0, d: 0, h: 0, curv: 0, wR: 0, wL: 0 },
    lap: 1, lapTime: 0, lastLap: 0, bestLap: 0, position: 1, finished: false, wrongWay: false,
    sim: { side: 0, ax: 0, ay: 0, latR: 0, slide: 0, cut: 0, gearT: 0, reverse: false, revT: 0, tc: 1, catch: 1, power: 1, pv: 0, rv: 0, bv: 0, dist: 0, wallT: 0, wallH: 0, hitCool: 0, ghost: 0, contact: 0, rough: 0, spinNow: 0, bal: 1.1 } };
}

// Raw controls (all analog) -> what the car gets. help = steering aid, auto = automatic throttle, direct = AI (already smooth).
export function assist(c, raw, dt, help, auto, direct) {
  const S = c.sim, P = c.spec.phys, u = c.speed, au = abs(u), V = TUNE;
  const inS = clamp(raw.steer || 0, -1, 1), inB = clamp(raw.brake || 0, 0, 1), inH = clamp(raw.handbrake || 0, 0, 1); let inT = clamp(raw.throttle || 0, 0, 1);
  // thumb smoothing: slower at speed, quick when the driver is catching a slide
  if (help && !direct) {
    const slow = clamp(au / 80, 0, 1), quick = S.slide > .3 ? .6 : 1, lag = (V.steerLag + .05 * slow) * quick, rate = V.steerRate * (1 - .45 * slow) / quick;
    c.steer += clamp((inS - c.steer) * (1 - Math.exp(-dt / lag)), -rate * dt, rate * dt);
  } else c.steer = direct ? inS : c.steer + (inS - c.steer) * (1 - Math.exp(-dt / .02));
  const s = c.steer;
  if (help) {
    // The wheels follow the direction the car is really moving (that is the countersteer help) and the thumb asks for slip on top of it,
    // so full thumb is always about the most the front tyres can give, at any speed and any slide angle.
    const expo = direct ? s : s * (1 - (1 - abs(s)) * (.15 + .35 * clamp(au / 80, 0, 1)));
    const flow = u > 1 ? Math.atan2(S.side - P.a * c.yawRate, Math.max(u, 4)) * clamp((u - 2) / 6, 0, 1) : 0;
    const span = P.lock + (P.apF * V.help - P.lock) * clamp((au - 3) / 9, 0, 1);
    // do not ask the front for more than the rear can balance (that is what spins a car), except in a slide the driver started
    const most = au > 9 ? 1 + (S.bal / V.help - 1) * (1 - S.slide) * (1 - inH) : 1;
    c.wheelSteer = clamp(flow + clamp(expo, -most, most) * span, -P.lock, P.lock);
  } else c.wheelSteer = s * (.7 + .3 * abs(s)) * Math.min(P.lock, P.apF * .8 + P.base * sideGrip(P, au) / Math.max(au * au, 1));      // aids off: plain steering, only the lock shrinks with speed
  // brake pedal doubles as reverse once stopped
  if (inB > .25 && u < .6 && !(inT > .3 && !auto)) { S.revT += dt; if (S.revT > .25) S.reverse = true; } else if (inB < .1 || u > 1) { S.revT = 0; if (u > -1 || inB < .1) S.reverse = false; }
  if (S.reverse) { c.throttle = inB; c.brake = 0; c.handbrake = inH; }
  else {
    if (auto) {
      const lift = V.autoLift * clamp((abs(s) - .8) / .2, 0, 1) * (1 - S.slide) * clamp((au - 9) / 6, 0, 1);
      inT = inB > .04 ? 0 : inH > .3 ? .75 : 1 - lift;
    }
    else if (help && !direct) inT *= 1 - V.helpLift * clamp((abs(s) - .8) / .2, 0, 1) * (1 - S.slide) * (1 - inH) * clamp((au - 9) / 6, 0, 1);
    c.throttle = direct ? inT : c.throttle + clamp(inT - c.throttle, -9 * dt, 5 * dt);
    c.brake = u < -.5 && inT > .2 ? inT : inB; c.handbrake = inH;
  }
  S.tc = help ? P.tc : auto ? Math.max(P.tc, .8) : P.tc * .5;      // a driver who cannot lift off needs more traction control
  S.catch = help ? 1 : V.bare;
}

export function stepCar(c, dt, T) {
  const P = c.spec.phys, S = c.sim, V = TUNE, t = c.track, cs = Math.cos(c.h), sn = Math.sin(c.h);
  let u = c.vx * cs - c.vz * sn, v = c.vx * sn + c.vz * cs, r = -c.yawRate;                          // forward, rightward, yaw rate + right
  const au = abs(u), delta = c.wheelSteer;
  // ground under each wheel
  const re = t.h - c.h, lx = Math.sin(re), ly = Math.cos(re) * P.wid * .43, df = t.d + P.a * lx, dr = t.d - P.b * lx;
  const s1 = T.surface(t.i, df - ly), s2 = T.surface(t.i, df + ly), s3 = T.surface(t.i, dr - ly), s4 = T.surface(t.i, dr + ly);
  const q1 = SURF[s1], q2 = SURF[s2], q3 = SURF[s3], q4 = SURF[s4], gf = (q1.grip + q2.grip) / 2, gr = (q3.grip + q4.grip) / 2;
  let top = q1, name = s1; if (q2.rank > top.rank) { top = q2; name = s2; } if (q3.rank > top.rank) { top = q3; name = s3; } if (q4.rank > top.rank) { top = q4; name = s4; }
  c.surface = name; const rough = S.rough = (q1.rough + q2.rough + q3.rough + q4.rough) / 4;
  // load on each axle
  const gE = G + P.df * u * u, Nf = clamp(gE * P.wf - S.ax * P.hl, gE * .15, gE * .85), Nr = gE - Nf;

  // engine and gears
  let drive = 0;
  if (S.reverse) { c.gear = -1; c.rpm = clamp(.15 + au / 16, 0, 1); drive = u > -14 ? -7 * c.throttle : 0; }
  else {
    if (c.gear < 1) c.gear = 1;
    const tops = P.tops; let rpm = u / tops[c.gear];
    S.gearT -= dt; S.cut -= dt;
    if (S.gearT <= 0) {
      if (rpm > .965 && c.gear < P.gears && S.slide < .6) { c.gear++; S.cut = P.shift; S.gearT = .28 + P.shift; }
      else if (c.gear > 1 && u < tops[c.gear - 1] * (c.brake > .2 ? .86 : .78)) { c.gear--; S.gearT = .11; }
      rpm = u / tops[c.gear];
    }
    const pull = Math.max(rpm, COLD);
    drive = P.pw * S.power * power(P, pull) / (tops[c.gear] * pull) * c.throttle * (S.cut > 0 ? .3 : 1);
    const show = clamp(Math.max(rpm, .12 + (rpm < COLD ? c.throttle * .3 : 0)) + S.spinNow * .12, .1, 1);
    c.rpm += (show - c.rpm) * (1 - Math.exp(-dt / .035));
  }
  // traction: what the driven tyres can pass on. Traction control keeps back the share the tyres need for cornering.
  let Df = drive * P.front, Dr = drive - Df, spin = 0;
  const keep = 1 - .75 * S.tc * S.latR * S.latR * (1 - S.slide), capR = P.muX * gr * Nr, capF = P.muX * gf * Nf;
  if (Df > capF * keep) Df = capF * keep;
  const most = capR * (keep + (1 - S.tc) * .8);
  if (Dr > most) Dr = most;
  if (Dr > capR) { spin = clamp((Dr / capR - 1) * 2.5, 0, 1); Dr = capR * (1 - .12 * spin); }
  S.spinNow = spin;
  // brakes, with anti-lock: grip is shared between both axles by load
  const hb = c.handbrake, Bf = c.brake * P.brk * gf * Nf, Br = Math.min(1, c.brake + hb * .35) * P.brk * gr * Nr;
  const ef = V.exFull * Math.min(1, abs(Df) / capF + c.brake), er = V.exFull * Math.min(1, abs(Dr) / capR + c.brake);

  // side forces
  const cw = Math.cos(delta), sw = Math.sin(delta), vf = v + P.a * r, af = Math.atan2(vf * cw - u * sw, Math.max(abs(u * cw + vf * sw), 4)), ar = Math.atan2(v - P.b * r, Math.max(au, 4));
  const xf = af / P.apF, xr = ar / P.apR, axr = abs(xr), beta = Math.atan2(v, Math.max(au, 4));
  // a slide is a state: it starts when the rear is well past its peak (or on the handbrake) and holds until the car is nearly straight again
  const want = u > 6 ? clamp(Math.max(S.slide > .4 ? (axr - .75) / .5 : (axr - 1.5) / 1.1, hb * .8 * clamp(axr, 0, 1)), 0, 1) : 0;
  S.slide += (want - S.slide) * (1 - Math.exp(-dt / (want > S.slide ? .08 : .22)));
  const loss = (1 - S.slide * (1 - P.slide) * V.slideHold) * (1 - hb * P.hb * (u > 3 ? 1 : 0)) * (1 - spin * P.spin);
  const y = Math.min(1, P.muR * gr * Nr * Math.sqrt(1 - er * er) * P.b / (P.muF * gf * Nf * Math.sqrt(1 - ef * ef) * P.a) * (1 + P.loose + .22 * c.brake) - clamp((axr - .95) * .8, 0, .6));
  let bite = tyre(xf); if (S.catch < 1) { const m = 1 + (y - 1) * S.catch * (1 - S.slide) * (1 - hb); bite = clamp(bite, -m, m); }      // steering help off: a set-up that leans to understeer
  const Ff = -bite * P.muF * V.grip * gf * Nf * Math.sqrt(1 - ef * ef), Fr = -tyre(xr) * P.muR * V.grip * gr * Nr * Math.sqrt(1 - er * er) * loss;
  S.latR = Math.min(axr, 1);
  S.bal = y < .995 ? y * (.667 + .333 * y * y) : V.help;                                              // slip share at which the front just matches the rear

  // sum up. Side force of a steered wheel also holds the car back; in a slide that is softened so drifting keeps its speed.
  const scrub = 1 - .55 * S.slide;
  let ax = Df * cw + Dr - Ff * sw * scrub, ay = Ff * cw + Df * sw + Fr;
  if (S.reverse) ax = Math.max(drive, -capR) - Ff * sw;
  const rollQ = (q1.drag + q2.drag + q3.drag + q4.drag) / 4 + (q1.visc + q2.visc + q3.visc + q4.visc) / 4 * au;
  const drag = P.cd * u * u * (1 - V.tow * c.draft);
  const hold = Bf + Br + S.slide * abs(Math.sin(beta)) * V.slideDrag + drag + P.roll + rollQ + (c.throttle < .05 ? .5 + au * .012 : 0);
  ax += V.towPush * c.draft * c.throttle;
  let rd = (P.a * Ff * cw - P.b * Fr) / P.iz - r * (.35 + 1.1 * S.slide);
  if (u > 9) rd += (ay / u - r) * V.settle * S.catch * (1 - S.slide) * (1 - hb);                      // damp the drift angle, not the turn
  // Slide help: the thumb picks the slide angle (into the turn = hold it, centre or opposite = straighten up) and the yaw follows softly.
  const hold01 = S.slide * S.catch * (1 - hb) * V.slideHelp * clamp((u - 5) / 4, 0, 1);
  if (hold01 > .01) {
    const g = beta < 0 ? 1 : -1, into = clamp(c.steer * g, 0, 1), aim = P.angle * Math.pow(into, .7);
    rd += (V.settle * (ay / u - r + g * (aim - abs(beta)) * 2.6) - rd) * hold01;
  }
  // beyond a safe angle, turn the nose back towards where the car is going
  const safe = P.angle + .08, over = abs(beta) - safe; if (over > 0 && u > 5) rd += Math.sign(beta) * Math.min(over, .6) * V.spinCatch * S.catch * 4 - r * 1.5 * S.catch;
  if (au < 4 && !S.reverse && c.throttle < .1) rd -= r * 4;

  u += ax * dt; const dv = hold * dt; u = abs(u) <= dv ? 0 : u - Math.sign(u) * dv;                  // resistances stop the car, never push it
  v += ay * dt; r += rd * dt;
  c.vx = u * cs + v * sn; c.vz = -u * sn + v * cs; c.yawRate = -r;
  c.x += c.vx * dt; c.z += c.vz * dt; c.h = wrapAngle(c.h - r * dt);
  c.speed = u; S.side = v;
  c.wheelSpin += (u * (1 - .9 * hb) + spin * 25) / .34 * dt; if (c.wheelSpin > 6283.185307179586) c.wheelSpin -= 6283.185307179586;

  // for effects, sound and the body
  const fast = clamp((au - 2) / 6, 0, 1), slip = clamp(Math.max((axr - .95) / 1.6, (abs(xf) - 1.08) / 1.2, spin * .8, hb * .8, c.brake > .85 ? .22 : 0), 0, 1) * Math.max(fast, spin);
  c.slip += (slip - c.slip) * (1 - Math.exp(-dt / .05));
  c.drifting = u > 7 && abs(beta) > (c.drifting ? .12 : .2);
  body(c, dt, ax - (u > .1 ? hold - drag * .6 : 0), ay, rough);
  T.locate(c.x, c.z, t.i, t);
}

// small springy body motion
export function body(c, dt, ax, ay, rough) {
  const P = c.spec.phys, S = c.sim, w = P.susp, k = 1 - Math.exp(-dt / .07);
  S.ax += (ax - S.ax) * k; S.ay += (ay - S.ay) * k;
  S.pv += ((S.ax * P.pitchK - c.pitch) * w * w - .9 * w * S.pv) * dt; c.pitch += S.pv * dt;
  S.rv += ((-S.ay * P.rollK - c.roll) * w * w - .9 * w * S.rv) * dt; c.roll += S.rv * dt;
  const au = abs(c.speed), shake = rough * Math.min(au / 25, 1) * .016 * (Math.sin(S.dist * 1.9) + .6 * Math.sin(S.dist * 3.3 + 1));
  S.bv += ((shake - c.bump) * 900 - 30 * S.bv) * dt; c.bump = clamp(c.bump + S.bv * dt, -.06, .06);
}

// ── walls ──
const L = { i: 0, s: 0, d: 0, h: 0, curv: 0, wR: 0, wL: 0 }, closest = { T: null, R: null, L: null };
// quick reject: the nearest the barrier comes within a few metres of each sample (barriers slant steeply at the chicanes)
function nearWalls(T) {
  const f = W => Float64Array.from(W, (_, i) => { let m = 1e9; for (let q = -7; q <= 7; q++) m = Math.min(m, W[(i + q + T.n) % T.n]); return m; });
  closest.T = T; closest.R = f(T.wallR); closest.L = f(T.wallL);
}
// Barrier test round the body outline. Position based, so speed cannot carry a car through: outside the line is outside.
export function collideWall(c, dt, T, events) {
  const P = c.spec.phys, S = c.sim, t = c.track, n = T.n, reach = P.len * .5 + 1.2;
  S.wallT = Math.max(0, S.wallT - dt); S.hitCool -= dt;
  if (closest.T !== T) nearWalls(T);
  // After a touch, ease the nose round to run along the barrier (forwards, unless the car is already going the other way): never pinned nose-in
  if (S.wallT > 0 && !S.reverse && dt) {
    const cs = Math.cos(c.h), sn = Math.sin(c.h), into = (cs * Math.sin(S.wallH) - sn * Math.cos(S.wallH)) * (t.d > 0 ? 1 : -1), back = cs * Math.cos(S.wallH) + sn * Math.sin(S.wallH) < -.6, quick = abs(c.speed) < 4 ? 40 : 10;
    if (into > .02) { const off = wrapAngle(S.wallH + (back ? Math.PI : 0) - c.h); c.yawRate += clamp(clamp(off * 3, -1.8, 1.8) - c.yawRate, -quick * dt, quick * dt); }
  }
  if (t.d > -closest.L[t.i] + reach && t.d < closest.R[t.i] - reach) return;
  for (let pass = 0; pass < 2; pass++) {
    const cs = Math.cos(c.h), sn = Math.sin(c.h); let deep = 0, nx = 0, nz = 0, rx = 0, rz = 0, wh = 0;
    for (let q = 0; q < 6; q++) {                                                      // four corners and the middle of each side (barriers bulge at the apexes)
      const f = (q < 2 ? .5 : q < 4 ? -.5 : 0) * P.len * .97, g = (q & 1 ? .5 : -.5) * P.wid, ox = f * cs + g * sn, oz = -f * sn + g * cs;
      T.locate(c.x + ox, c.z + oz, t.i, L);
      const right = L.d > 0, W = right ? T.wallR : T.wallL, side = right ? 1 : -1; if (abs(L.d) < (right ? closest.R : closest.L)[L.i] - .5) continue;
      // the barrier piece beside this corner, as a straight segment between two samples: start at the nearest sample and step along until it is beside us
      const px = c.x + ox, pz = c.z + oz; let i = L.i, ax = 0, az = 0, tx = 0, tz = 0;
      for (let k = 0, dir = 0; k < 9; k++) {
        const j = (i + 1) % n; ax = T.x[i] + Math.sin(T.h[i]) * W[i] * side; az = T.z[i] + Math.cos(T.h[i]) * W[i] * side;
        tx = T.x[j] + Math.sin(T.h[j]) * W[j] * side - ax; tz = T.z[j] + Math.cos(T.h[j]) * W[j] * side - az;
        const ln = Math.hypot(tx, tz) || 1; tx /= ln; tz /= ln; const at = (px - ax) * tx + (pz - az) * tz;
        if (at > ln && dir >= 0) { i = j; dir = 1; } else if (at < 0 && dir <= 0) { i = (i + n - 1) % n; dir = -1; } else break;
      }
      const mx = tz * side, mz = -tx * side;                                                          // inward normal
      const pen = -((px - ax) * mx + (pz - az) * mz);
      if (pen > deep) { deep = pen; nx = mx; nz = mz; rx = ox; rz = oz; wh = Math.atan2(-tz, tx); }
    }
    if (!deep) break;
    c.x += nx * deep; c.z += nz * deep;
    const w = c.yawRate, qx = c.vx + w * rz, qz = c.vz - w * rx, vn = qx * nx + qz * nz, arm = rz * nx - rx * nz, tx = -nz, tz = nx, vt = qx * tx + qz * tz;
    if (vn < 0) {
      const J = -(1 + (vn < -3 ? .16 : 0)) * vn / (1 + arm * arm / P.iz * .35), Jt = -clamp(vt, -.07 * J, .07 * J);                // light rub: scrape along, do not stick
      c.vx += nx * J + tx * Jt; c.vz += nz * J + tz * Jt;
      c.yawRate = clamp(w + J * arm / P.iz * .35, -2.2, 2.2);
      const force = clamp(-vn / 22, 0, 1);
      if (S.hitCool <= 0 && force > .03) { events.push({ type: "hit", car: c, force, x: c.x + rx, z: c.z + rz, wall: true }); S.hitCool = .18; S.pv += force * 1.2; S.bv += force * .8; }
    }
    S.wallT = .25; S.wallH = wh;
  }
  const cs = Math.cos(c.h), sn = Math.sin(c.h); c.speed = c.vx * cs - c.vz * sn; S.side = c.vx * sn + c.vz * cs;
  T.locate(c.x, c.z, t.i, t);
}

// ── car against car: oriented boxes, one soft impulse each ──
export function collidePair(A, B, dt, events) {
  const dx = A.x - B.x, dz = A.z - B.z, P = A.spec.phys, Q = B.spec.phys, far = (P.len + Q.len) * .56; if (dx * dx + dz * dz > far * far) return false;
  const ca = Math.cos(A.h), sa = Math.sin(A.h), cb = Math.cos(B.h), sb = Math.sin(B.h), cr = abs(ca * cb + sa * sb), sr = abs(sa * cb - ca * sb);
  const la = P.len / 2, wa = P.wid / 2, lb = Q.len / 2, wb = Q.wid / 2;
  let best = 1e9, nx = 0, nz = 0;
  for (let k = 0; k < 4; k++) {                                                                       // separating axis test, normal points from B to A
    const c = k < 2 ? ca : cb, s = k < 2 ? sa : sb, X = k & 1 ? s : c, Z = k & 1 ? c : -s, dist = dx * X + dz * Z;
    const span = k === 0 ? la + lb * cr + wb * sr : k === 1 ? wa + lb * sr + wb * cr : k === 2 ? lb + la * cr + wa * sr : wb + la * sr + wa * cr;
    const pen = span - abs(dist); if (pen <= 0) return false;
    if (pen < best) { best = pen; const g = dist < 0 ? -1 : 1; nx = X * g; nz = Z * g; }
  }
  // contact point: mean of the corners of each box that lie inside the other
  let px = 0, pz = 0, m = 0;
  for (let k = 0; k < 8; k++) {
    const a = k < 4, f = (k & 1 ? 1 : -1) * (a ? la : lb), g = (k & 2 ? 1 : -1) * (a ? wa : wb), c = a ? ca : cb, s = a ? sa : sb, M = a ? A : B, O = a ? B : A;
    const x = M.x + f * c + g * s, z = M.z - f * s + g * c, ex = x - O.x, ez = z - O.z, oc = a ? cb : ca, os = a ? sb : sa;
    if (abs(ex * oc - ez * os) <= (a ? lb : la) + .02 && abs(ex * os + ez * oc) <= (a ? wb : wa) + .02) { px += x; pz += z; m++; }
  }
  if (m) { px /= m; pz /= m; } else { px = (A.x + B.x) / 2; pz = (A.z + B.z) / 2; }
  const ia = 1 / P.mass, ib = 1 / Q.mass, fix = Math.max(0, best - .015) * .85 / (ia + ib);
  A.x += nx * fix * ia; A.z += nz * fix * ia; B.x -= nx * fix * ib; B.z -= nz * fix * ib;
  const rax = px - A.x, raz = pz - A.z, rbx = px - B.x, rbz = pz - B.z;
  const rvx = A.vx + A.yawRate * raz - B.vx - B.yawRate * rbz, rvz = A.vz - A.yawRate * rax - B.vz + B.yawRate * rbx, vn = rvx * nx + rvz * nz;
  A.sim.contact = B.sim.contact = .4;
  if (vn >= 0) return true;
  const yaw = .22, ta = raz * nx - rax * nz, tb = rbz * nx - rbx * nz;                                 // yaw is kept mild: a bump shoves, it does not spin
  const J = -(vn < -2 ? 1.22 : 1) * vn / (ia + ib + yaw * (ta * ta * ia / P.iz + tb * tb * ib / Q.iz)), vt = rvx * -nz + rvz * nx, Jt = clamp(-vt / (ia + ib), -.1 * J, .1 * J);
  const ix = nx * J - nz * Jt, iz = nz * J + nx * Jt;
  A.vx += ix * ia; A.vz += iz * ia; B.vx -= ix * ib; B.vz -= iz * ib;
  A.yawRate = clamp(A.yawRate + clamp(J * ta * ia / P.iz * yaw, -.45, .45), -2.5, 2.5); B.yawRate = clamp(B.yawRate - clamp(J * tb * ib / Q.iz * yaw, -.45, .45), -2.5, 2.5);
  const force = clamp(-vn / 14, 0, 1);
  if (force > .03 && A.sim.hitCool <= 0 && B.sim.hitCool <= 0) {
    const p = B.isPlayer ? B : A; events.push({ type: "hit", car: p, other: p === A ? B : A, force, x: px, z: pz, wall: false });
    A.sim.hitCool = B.sim.hitCool = .18; A.sim.pv += force * .6; B.sim.pv += force * .6;
  }
  return true;
}
