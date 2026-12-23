// A stand-in for a person on a phone: automatic throttle, on/off-ish brake, coarse thumb with 100 ms delay, noise and imperfect judgement.
import { TUNE, sideGrip, brakeGrip } from "../../js/physics.js";
import { racingLine } from "../../js/ai.js";
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export function phoneBot(T, rnd, { delay = .1, noise = .08, care = .82, lineUse = .7, gain = .95, far = .55 } = {}) {
  const q = [], out = { steer: 0, throttle: 0, brake: 0, handbrake: 0 }, p = {}, L = racingLine(T); let t = 0, next = 0, st = 0, br = 0, wob = 0, judge = 1, corner = false;
  let dodge = 0;
  return (c, dt, cars) => {
    t += dt;
    if (t >= next) {                                          // looks and decides 20 times a second
      next += .05; const u = Math.max(c.speed, 3), P = c.spec.phys, k0 = c.track.i;
      // aims at a point on the road ahead, roughly on the line, from the way the car is moving
      const look = clamp(5 + u * far, 8, 90), i = (k0 + Math.round(look / T.step)) % T.n; 
      // sees the car in front and steers for the side with more road; lifts off (brakes) if it cannot get by
      let block = 0; if (cars) { let side = 0; for (const o of cars) if (o !== c) { const g = o.sim.dist - c.sim.dist; if (g > 0 && g < 9 + Math.max(0, u - o.speed) * 1.6 && Math.abs(o.track.d - c.track.d) < 2.6) { side = o.track.d > 0 ? -1 : 1; if (g < 7 && u > o.speed + 1) block = 1; dodge += (o.track.d + side * 2.9 - L.off[i] * lineUse - dodge) * .4; } } if (!side) dodge *= .93; }
      T.at(c.track.s + look, clamp(L.off[i] * lineUse + dodge, -T.wL[i] + 1.2, T.wR[i] - 1.2), p);
      const dx = p.x - c.x, dz = p.z - c.z, dir = c.speed > 4 ? Math.atan2(-c.vz, c.vx) : c.h; let a = dir - Math.atan2(-dz, dx); a = Math.atan2(Math.sin(a), Math.cos(a));
      const want = 2 * Math.sin(a) / Math.hypot(dx, dz) * u * u / sideGrip(P, u);
      wob = wob * .8 + (rnd() - .5) * noise * 1.2; st = Math.round(clamp(want * gain + wob, -1, 1) * 10) / 10;      // tenths: a coarse thumb
      // brakes when the coming bend looks too fast; misjudges each bend a little
      let need = 0, bend = 0; for (let d = 0; d < 260; d += 6) { const j = (k0 + Math.round(d / T.step)) % T.n, k = Math.abs(L.k[j]) * 1.08; if (d < 90) bend = Math.max(bend, k); const v = Math.sqrt(sideGrip(P, Math.min(u, 45)) * care * judge / Math.max(k, 1e-4)); if (u > v) need = Math.max(need, (u * u - v * v) / (2 * Math.max(d - u * .12, 2))); }
      if (bend > 1 / 150 && !corner) judge = 1 + (rnd() - .5) * .16; corner = bend > 1 / 150;
      const lim = brakeGrip(P, u) * .72; br = need > lim ? 1 : need < lim * (br ? .35 : 1) ? 0 : br;
      q.push([t + delay, st, Math.max(br, block)]);
    }
    while (q.length && q[0][0] <= t) { const e = q.shift(); out.steer = e[1]; out.brake = e[2]; }
    return out;
  };
}
