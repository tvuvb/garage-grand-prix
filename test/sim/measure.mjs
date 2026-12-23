// Prints the measured game figures per car: node test/sim/measure.mjs
import { CARS, straight, braking, cornering, slideTest, powerOut } from "./bench.mjs";
const f = (v, d = 1) => v == null ? "-" : v.toFixed(d), rows = [];
for (const c of CARS) {
  const s = straight(c), sl = slideTest(c);
  const po = powerOut(c);
  rows.push({ car: c.id, "0-100": f(s.t100, 2), "0-200": f(s.t200), "0-300": f(s.t300), "v@1km": f(s.v1000, 0), top: f(s.top, 0), "100-0 m": f(braking(c, 100)), "300-0 m": f(braking(c, 300), 0),
    "g@80": f(cornering(c, 80).g, 2), "g@150": f(cornering(c, 150).g, 2), "g@250": f(cornering(c, 250).g, 2), "g half": f(cornering(c, 150, .5).g, 2), "slip°": f(cornering(c, 150).beta * 57, 1),
    "power tail°": f(po.beta, 0), "spin s": f(po.spin), "slide max": f(sl.max, 0), held: f(sl.held), "v after": f(sl.vEnd, 0), "recover s": f(sl.tRec, 2), "after°": f(sl.peakAfter, 1) });
}
console.table(rows);
