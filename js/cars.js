// The five cars. `facts` are the researched real figures (research/cars.json); `facts.est` lists the ones that are estimates.
// `phys` is the game version: real top speeds, and roughly half of the real power gap, so the car you pick matters.
// At Monza the One:1 is quickest, then P1 GTR, GT3 RS, Murciélago, AMG; on twisty circuits the GT3 RS comes out on top (test/sim/circuits.mjs).
//
// phys, per unit of mass, SI units:
//   mass kg (only used in contact) · len/wid body · base wheelbase · wf front weight share · iz yaw radius of gyration squared (small = eager)
//   muF/muR sideways grip front/rear (muF < muR pushes wide, muF > muR rotates) · muX drive grip · df downforce per v² (1/m) · brk braking grip
//   pw engine W/kg · low share of peak power left at half revs (1 = flat electric shove) · top m/s · g1 top of first gear m/s · gears · shift s of cut
//   front drive share to the front axle · hl centre-of-gravity height / wheelbase (weight transfer) · apF/apR slip angle at peak grip (big = lazy, progressive)
//   slide rear grip kept while sliding · hb how much the handbrake takes away · tc traction control share · spin loss of rear side grip when the wheels spin
//   pitchK/rollK body lean per m/s² · susp body spring rad/s · loose how far past balance the steering help lets the tail go · angle slide angle held at full thumb, rad · eye driver's eye [forward of centre, up, right], metres: just behind the windscreen base
// Classes, quickest first: cars that lap within a few seconds of each other. `cls` on each car.
export const CLASSES = [["race", "Race"], ["hyper", "Hyper"], ["super", "Super"], ["sport", "Sport"]];
export const CARS = [
  { id: "one1", name: "One:1", maker: "Koenigsegg", short: "ONE:1", year: 2014, cls: "race", colour: "#a9adb2",
    facts: { power_hp: 1360, weight_kg: 1360, drive: "RWD", zeroTo100: 2.8, top_kmh: 440, engine: "5.0 twin-turbo V8", torque_nm: 1371, gears: 7, zeroTo200: 6.6, brake100_m: 28, redline_rpm: 8250,
      est: ["gears", "zeroTo100", "zeroTo200"] },
    blurb: "One horsepower for every kilo, all of it through the rear tyres. Be patient out of slow corners, then nothing here will catch it.",
    phys: { mass: 1440, len: 4.50, wid: 2.06, base: 2.66, wf: .44, iz: 1.72, muF: 1.875, muR: 1.855, muX: 1.85, df: .00072, brk: 1.85, pw: 455, low: .68, top: 122, g1: 25, gears: 7, shift: .09,
      front: 0, hl: .094, apF: .125, apR: .120, slide: .66, hb: .62, tc: .6, spin: .6, loose: .06, angle: .66, pitchK: .0030, rollK: .0024, susp: 11, eye: [.80, 1.12, -.30] } },
  { id: "gt3rs", name: "911 GT3 RS", maker: "Porsche", short: "GT3 RS", year: 2022, cls: "super", colour: "#f2f3f1",
    facts: { power_hp: 525, weight_kg: 1450, drive: "RWD", zeroTo100: 3.2, top_kmh: 296, engine: "4.0 flat-six", torque_nm: 465, gears: 7, zeroTo200: 10.6, brake100_m: 28.2, redline_rpm: 9000,
      est: ["redline_rpm"] },
    blurb: "The least power and the most wing. Brake later than anyone, and carry the speed. Long straights hurt it; twisty tracks are where it wins.",
    phys: { mass: 1530, len: 4.57, wid: 1.90, base: 2.457, wf: .39, iz: 1.42, muF: 2.34, muR: 2.29, muX: 1.55, df: .00145, brk: 1.98, pw: 345, low: .42, top: 84, g1: 22, gears: 7, shift: .05,
      front: 0, hl: .110, apF: .110, apR: .125, slide: .72, hb: .66, tc: .92, spin: .30, loose: .03, angle: .55, pitchK: .0026, rollK: .0020, susp: 14, eye: [.50, 1.14, -.30] } },
  { id: "amggt", name: "AMG GT 63 PRO", maker: "Mercedes-AMG", short: "AMG GT", year: 2025, cls: "super", colour: "#a9adb2",
    facts: { power_hp: 612, weight_kg: 1940, drive: "AWD", zeroTo100: 3.2, top_kmh: 317, engine: "4.0 twin-turbo V8", torque_nm: 850, gears: 9, zeroTo200: 10.9, brake100_m: 32, redline_rpm: 7000,
      est: ["brake100_m", "redline_rpm"] },
    blurb: "Two tonnes with four driven wheels. It leaps off the line and never bites, but turn in too fast and it slides on, nose first.",
    phys: { mass: 2020, len: 4.73, wid: 1.98, base: 2.70, wf: .54, iz: 2.15, muF: 2.02, muR: 2.13, muX: 1.45, df: .0005, brk: 1.84, pw: 330, low: .74, top: 88, g1: 18, gears: 9, shift: .08,
      front: .38, hl: .127, apF: .140, apR: .130, slide: .76, hb: .58, tc: .95, spin: .25, loose: 0, angle: .46, pitchK: .0046, rollK: .0042, susp: 9, eye: [.42, 1.31, -.30] } },
  { id: "murcielago", name: "Murciélago LP 670-4 SV", maker: "Lamborghini", short: "MURCI SV", year: 2009, cls: "super", colour: "#4a5058", accent: "#f07a13",
    facts: { power_hp: 670, weight_kg: 1659, drive: "AWD", zeroTo100: 3.2, top_kmh: 342, engine: "6.5 V12", torque_nm: 660, gears: 6, zeroTo200: 9.9, brake100_m: 33, redline_rpm: 8000,
      est: ["gears", "brake100_m", "redline_rpm"] },
    blurb: "A big old V12 with little wing to lean on. Brake early, turn in gently, and enjoy the noise on the way out.",
    phys: { mass: 1740, len: 4.71, wid: 2.06, base: 2.665, wf: .43, iz: 1.95, muF: 2.02, muR: 2.01, muX: 1.45, df: .0005, brk: 1.79, pw: 350, low: .46, top: 95, g1: 26, gears: 6, shift: .17,
      front: .28, hl: .116, apF: .145, apR: .150, slide: .58, hb: .68, tc: .5, spin: .40, loose: .09, angle: .74, pitchK: .0040, rollK: .0036, susp: 8.5, eye: [.90, 1.12, -.30] } },
  { id: "p1gtr", name: "P1 GTR", maker: "McLaren", short: "P1 GTR", year: 2015, cls: "race", colour: "#f4f5f6",
    facts: { power_hp: 1000, weight_kg: 1440, drive: "RWD", zeroTo100: 2.7, top_kmh: 362, engine: "3.8 twin-turbo V8 hybrid", torque_nm: 1000, gears: 7, zeroTo200: 6.5, brake100_m: 27, redline_rpm: 8100,
      est: ["torque_nm", "gears", "zeroTo200", "brake100_m", "redline_rpm"] },
    blurb: "A track car on slicks with an electric kick. Razor sharp and glued down at speed, but it snaps if you are clumsy with it.",
    phys: { mass: 1520, len: 4.64, wid: 2.00, base: 2.67, wf: .42, iz: 1.50, muF: 2.03, muR: 2.00, muX: 1.92, df: .00095, brk: 1.88, pw: 394, low: .88, top: 100.5, g1: 24, gears: 7, shift: .05,
      front: 0, hl: .088, apF: .095, apR: .100, slide: .62, hb: .64, tc: .55, spin: .45, loose: .04, angle: .58, pitchK: .0022, rollK: .0017, susp: 15, eye: [.94, 1.12, -.28] } },
];
// 0..1 bars for the menu. Set from the measured game figures (test/sim/measure.mjs), so they are honest about how the cars drive here.
const BARS = {
  one1: { speed: 1, accel: 1, grip: .6, brakes: .66, drift: .84 }, gt3rs: { speed: .5, accel: .56, grip: 1, brakes: 1, drift: .62 },
  amggt: { speed: .57, accel: .68, grip: .62, brakes: .6, drift: .45 }, murcielago: { speed: .65, accel: .62, grip: .56, brakes: .5, drift: 1 },
  p1gtr: { speed: .75, accel: .95, grip: .76, brakes: .8, drift: .68 },
};
for (const c of CARS) { c.bars = BARS[c.id]; c.est = c.facts.est; }        // est: facts that are estimates ("about")
export const carById = id => CARS.find(c => c.id === id) || CARS[0];
