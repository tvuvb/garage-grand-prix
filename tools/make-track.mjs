// Turns the TUMFTM circuit CSVs into data/<id>.js. Usage: node tools/make-track.mjs <tum repo dir> [id ...]
import fs from "node:fs";
const [, , dir, ...only] = process.argv, rd = f => fs.readFileSync(f, "utf8").trim().split("\n").filter(l => l[0] !== "#").map(l => l.split(",").map(Number));
const f = a => JSON.stringify(a.map(p => p.map(v => +v.toFixed(2))));
const C = (name, dir, from, apex, to, run, board) => ({ name, dir, from, apex, to, run, ...(board ? { board: true } : {}) });      // board: 150/100/50 boards and heavy braking marks
const CIRCUITS = {
  monza: {
    file: "Monza", title: "Autodromo Nazionale Monza", name: "Monza", circuit: "Autodromo Nazionale", country: "Italy", theme: "park",
    startShift: 290, flying: { back: 430, speed: 62 },
    corners: [C("Variante del Rettifilo", "both", 905, 932, 1002, "asphalt", 1), C("Curva Grande", "right", 1093, 1400, 1650, "grass"), C("Variante della Roggia", "both", 2115, 2145, 2215, "gravel", 1),
      C("Lesmo 1", "right", 2470, 2598, 2625, "gravel", 1), C("Lesmo 2", "right", 2845, 2874, 2915, "gravel"), C("Variante Ascari", "both", 3925, 3950, 4170, "gravel", 1), C("Curva Alboreto", "right", 5105, 5150, 5480, "gravel", 1)]
  },
  budapest: {
    file: "Budapest", title: "Hungaroring, near Budapest", name: "Budapest", circuit: "Hungaroring", country: "Hungary", theme: "valley",
    startShift: 0, flying: { back: 165, speed: 40 },
    corners: [C("Turn 1", "right", 588, 641, 689, "asphalt", 1), C("Turn 2", "left", 1079, 1153, 1223, "asphalt", 1), C("Turn 3", "right", 1313, 1343, 1363, "grass"), C("Turn 4", "left", 1792, 1816, 1846, "gravel", 1),
      C("Turn 5", "right", 1988, 2026, 2144, "gravel"), C("Turns 6 and 7", "both", 2362, 2384, 2446, "gravel", 1), C("Turn 8", "left", 2564, 2622, 2634, "gravel"), C("Turn 9", "right", 2686, 2726, 2784, "gravel"),
      C("Turn 10", "left", 2906, 2934, 2979, "grass"), C("Turn 11", "right", 3071, 3099, 3171, "gravel"), C("Turn 12", "right", 3513, 3531, 3569, "asphalt", 1), C("Turn 13", "left", 3729, 3751, 3875, "gravel", 1), C("Turn 14", "right", 3995, 4011, 4204, "gravel")]
  }
};
for (const [id, { file, title, corners, ...head }] of Object.entries(CIRCUITS)) if (!only.length || only.includes(id)) fs.writeFileSync(`data/${id}.js`, `// ${title}. Source: github.com/TUMFTM/racetrack-database (LGPL-3.0), based on OpenStreetMap data (c) OpenStreetMap contributors.
// centre: [x_m, y_m, width_right_m, width_left_m]; line: racing line [x_m, y_m]. Closed loops, no height data.
// startShift: metres from the first map point to the start line. Corner distances are along the map's centre line, before the shift.
// flying: where a time trial begins (metres before the line, m/s). Made by tools/make-track.mjs.
export default {
id: "${id}", ${Object.entries(head).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(", ")},
corners: [
${corners.map(c => "  " + JSON.stringify(c)).join(",\n")}
],
centre: ${f(rd(`${dir}/tracks/${file}.csv`))},
line: ${f(rd(`${dir}/racelines/${file}.csv`))}
};
`);
