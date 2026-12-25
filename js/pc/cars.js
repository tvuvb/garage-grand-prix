// Cars that only the PC version has. A phone never loads this file, so it keeps its five cars. Plain data, so the driving tests can read it too.
// spec: as in ../cars.js, with its menu bars · engine: as in ENGINES (../audio.js) · the rest: what ../carmodel.js keeps for each car
export const MORE = [{
  spec: { id: "p963", name: "963", maker: "Porsche", short: "963", year: 2023, colour: "#d3141b",
    facts: { power_hp: 680, weight_kg: 1030, drive: "RWD", zeroTo100: 2.8, top_kmh: 330, engine: "4.6 twin-turbo V8 hybrid", torque_nm: 700, gears: 7, zeroTo200: 6.6, brake100_m: 24, redline_rpm: 8360,
      est: ["zeroTo100", "zeroTo200", "torque_nm", "brake100_m"] },
    blurb: "A Le Mans prototype. The faster you go, the harder it holds the road, so trust it in quick corners and take care in slow ones.",
    phys: { mass: 1110, len: 5.12, wid: 2.00, base: 3.148, wf: .47, iz: 1.62, muF: 2.02, muR: 2.03, muX: 1.80, df: .00185, brk: 1.88, pw: 385, low: .80, top: 93, g1: 26, gears: 7, shift: .04,
      front: 0, hl: .082, apF: .092, apR: .100, slide: .60, hb: .60, tc: .85, spin: .40, loose: .02, angle: .50, pitchK: .0014, rollK: .0011, susp: 17, eye: [.60, .98, -.19] },
    bars: { speed: .63, accel: .87, grip: .9, brakes: .9, drift: .6 } },
  engine: { cyl: 8, redline: 8360, burble: 0.42, formants: [210, 760, 1900], roll: 0.82, grit: 0.36, drive: 2.2, turbo: 0.45 },
  record: { brand: "Porsche", model: "963", spec: "", color: "Red", detail: "white front, black tail, Penske colours", finish: "Gloss", year: 2023, premium: true, level: "german" },
  model: new URL("../models/pc/p963.js", import.meta.url).href, trim: { near: [-0.02, 0], far: [0, 0] },
  cabin: { reach: 0.84, drop: 0.335, weave: 1, dash: 0.022, lip: "#D3141B", mark: "#D3141B", spoke: "#141518", yoke: 1, hood: 0.0, face: "#7fd0ff" },
}];
