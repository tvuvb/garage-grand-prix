// Helpers for the driving tests: a flat endless test pad with the same interface as the track, and one-car test drives.
import { getTrack } from "../../js/tracks.js";
import { CARS } from "../../js/cars.js";
import { createCar, stepCar, assist } from "../../js/physics.js";
export const track = getTrack("monza");
export const pad = { n: 1, length: 1e9, locate(x, z, hint, o) { o.i = 0; o.s = x; o.d = z; o.h = 0; o.curv = 0; o.wR = o.wL = 1e6; return o; }, surface: () => "road" };
export const DT = 1 / 120;
export const onPad = (spec, speed = 0) => { const c = createCar(spec, true); c.vx = c.speed = speed; while (c.gear < spec.phys.gears && speed > spec.phys.tops[c.gear] * .95) c.gear++; return c; };
export function drive(c, raw, { dt = DT, help = true, auto = false, T = pad } = {}) { assist(c, raw, dt, help, auto, false); stepCar(c, dt, T); }

export function straight(spec) {
  const c = onPad(spec), raw = { throttle: 1 }, o = {}; let t = 0;
  while (t < 90) {
    drive(c, raw); t += DT; const k = c.speed * 3.6;
    if (!o.t100 && k >= 100) o.t100 = t; if (!o.t200 && k >= 200) o.t200 = t; if (!o.t300 && k >= 300) o.t300 = t; if (!o.d1000 && c.x >= 1000) o.v1000 = k, o.d1000 = 1;
  }
  o.top = c.speed * 3.6; delete o.d1000; return o;
}
export function braking(spec, kmh) { const c = onPad(spec, kmh / 3.6), raw = { brake: 1 }; let t = 0; while (c.speed > .3 && t < 20) { drive(c, raw); t += DT; } return c.x; }
// steady cornering: hold speed with a simple throttle, full steer, report side g
export function cornering(spec, kmh, steer = 1) {
  const v = kmh / 3.6, c = onPad(spec, v), raw = { steer, throttle: 0, brake: 0 }; let sum = 0, n = 0, slide = 0;
  for (let t = 0; t < 5; t += DT) {
    raw.throttle = Math.max(0, Math.min(1, .3 + (v - c.speed) * .5)); drive(c, raw); c.x = c.z = 0;
    const s = v / Math.max(c.speed, 1); c.vx *= s; c.vz *= s;
    if (t > 2.5) { sum += Math.abs(c.yawRate * v); n++; slide = Math.max(slide, Math.abs(c.sim.side / v)); }
  }
  return { g: sum / n / 9.81, beta: slide };
}
// handbrake flick from 120 km/h, then hold the slide on throttle and steering, then let go
export function slideTest(spec, { hold = 2, help = true, auto = true } = {}) {
  const c = onPad(spec, 120 / 3.6), raw = { steer: 0, throttle: auto ? 0 : 1, brake: 0, handbrake: 0 }; let max = 0, held = 0, vEnd = 0, tRec = 0, peakAfter = 0, h0 = 0; const B = () => Math.atan2(c.sim.side, Math.max(c.speed, 1)) * 57.3;
  for (let t = 0; t < 7; t += DT) {
    const b = Math.abs(B());
    if (t < .45) { raw.steer = 1; raw.handbrake = t > .1 ? 1 : 0; }
    else if (t < .45 + hold) { raw.handbrake = 0; raw.steer = Math.max(-1, Math.min(1, .45 + (28 - b) * .035)); if (b > 12) held += DT; vEnd = c.speed * 3.6; max = Math.max(max, b); h0 = c.h; }
    else { raw.steer = 0; if (!tRec && b < 4 && Math.abs(c.yawRate) < .15) tRec = t - .45 - hold; if (tRec) peakAfter = Math.max(peakAfter, b); }
    drive(c, raw, { help, auto });
  }
  return { max, held, vEnd, tRec, peakAfter, turned: Math.abs(h0) * 57.3 };
}
export { CARS };
// out of a slow corner: 65 km/h, 70 % thumb, full throttle. How far does the tail step out, how much do the tyres spin?
export function powerOut(spec, steer = .7) { const c = onPad(spec, 18), raw = { steer: 0, throttle: 1 }; let beta = 0, spin = 0; for (let t = 0; t < 3; t += DT) { raw.steer = t < 2 ? steer : 0; drive(c, raw); beta = Math.max(beta, Math.abs(Math.atan2(c.sim.side, c.speed)) * 57.3); if (c.sim.spinNow > .05) spin += DT; } return { beta, spin, end: Math.abs(c.sim.side) }; }
