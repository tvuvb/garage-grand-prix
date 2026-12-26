// Turns track-atlas' Circuit de la Sarthe into data/lemans.js and data/lemans-straight.js (the same lap without the two chicanes on the
// Mulsanne Straight). Usage: node tools/make-lemans.mjs <track-atlas dir>
// Source: github.com/tobi/track-atlas: road edges and middle measured from IGN BD ORTHO and LiDAR HD (Etalab 2.0), roads and buildings from
// OpenStreetMap (ODbL). The way past the chicanes is the public road itself, OSM ways 159588886 and 159588885.
import fs from "node:fs";
import { createTrack } from "../js/track.js";
import { racingLine } from "../js/ai.js";
const dir = process.argv[2] + "/tracks/circuit-de-la-sarthe/raw/", read = f => JSON.parse(fs.readFileSync(dir + f, "utf8"));
const surface = read("surface-24h.json"), ways = read("context-sources/osm-surroundings.json").ways, atlas = read("track.json");
const layout = (atlas.layouts || [atlas]).find(l => l.id === "24h"), points = id => layout.point_layers.find(l => l.id === id).items;

/* ── degrees to metres, round the middle of the circuit ── */
const LON = 0.2253, LAT = 47.937, f = LAT * Math.PI / 180;
const KX = 111412.84 * Math.cos(f) - 93.5 * Math.cos(3 * f) + 0.118 * Math.cos(5 * f), KY = 111132.95 - 559.82 * Math.cos(2 * f) + 1.175 * Math.cos(4 * f);
const metres = ([lon, lat]) => [(lon - LON) * KX, (lat - LAT) * KY];
// nearest point on a closed line: { s: metres along it, d: metres to the right of it }
function nearest(line, p) {
  let best = 1e9, s = 0, d = 0, at = 0;
  for (let i = 0; i < line.length; i++) {
    const a = line[i], b = line[(i + 1) % line.length], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1e-9, t = Math.min(1, Math.max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (len * len)));
    const q = Math.hypot(a[0] + dx * t - p[0], a[1] + dy * t - p[1]); if (q < best) { best = q; s = at + len * t; d = q * Math.sign(dy * (p[0] - a[0]) - dx * (p[1] - a[1])); }
    at += len;
  }
  return { s, d };
}
const STEP = 5;
function even(line, step) {                                   // evenly spaced points, any number of columns
  const n = line.length, at = [0]; for (let i = 0; i < n; i++) at.push(at[i] + Math.hypot(line[(i + 1) % n][0] - line[i][0], line[(i + 1) % n][1] - line[i][1]));
  const count = Math.round(at[n] / step), out = [];
  for (let k = 0, j = 0; k < count; k++) { const s = k / count * at[n]; while (at[j + 1] < s) j++; const t = (s - at[j]) / (at[j + 1] - at[j] || 1); out.push(line[j].map((v, c) => v + (line[(j + 1) % n][c] - v) * t)); }
  return out;
}
// weighted mean over ±r metres, column by column
const soft = (a, r) => { const w = Math.round(r / STEP), n = a.length; return a.map((_, i) => a[i].map((_, c) => { let v = 0, q = 0; for (let k = -w; k <= w; k++) { const g = Math.exp(-4.5 * (k / w) ** 2); v += a[(i + k + n) % n][c] * g; q += g; } return v / q; })); };

// Lay-bys and junctions push the measured middle of the public road about by a metre or two, which would put corners where there are none:
// there, and past the pits, it is drawn much smoother. Metres from the first point of the map.
const COUNTRY = [[0, 300], [2080, 3850], [4260, 5790], [6190, 7480], [7760, 9420], [10180, 11180], [13430, 13700]];
function calm(line) {
  const near = soft(line, 18), far = soft(line, 150), mix = soft(line.map((_, i) => [COUNTRY.some(([a, b]) => i * STEP > a && i * STEP < b) ? 1 : 0]), 60);
  return near.map((p, i) => p.map((v, c) => v + (far[i][c] - v) * mix[i][0]));
}

/* ── the road ── */
const middle = surface.midline.map(metres), left = surface.edges.left.map(metres), right = surface.edges.right.map(metres);
// Half of the measured width, but no lay-bys, junctions or run-off: those come out as sudden bulges.
const half = p => Math.min(6.6, Math.max(4.7, (Math.abs(nearest(left, p).d) + Math.abs(nearest(right, p).d)) / 2));
const START = 13643 - 115;                                    // the finish line: 115 m before the first point of the atlas
// Past the chicanes: the OSM way, and the stretch of the measured lap that it replaces, in metres of the finished lap.
const BYPASS = [["159588886", 3890, 4190], ["159588885", 5860, 6160]], EASE = 30;
function road() {
  const line = even(middle, STEP), width = soft(line.map(p => [half(p)]), 90), shape = calm(line), pit = p => { const s = nearest(middle, p).s; return s > START - 90 || s < 260; };
  return shape.map((p, i) => [...p, ...(pit(p) ? [6.6, 6.6] : [width[i][0], width[i][0]])]);
}
// The same road, dead straight past both chicanes. Everything outside those two stretches stays the same point for point.
function straighten(centre, line) {
  const cuts = [];
  for (const [id, a, b] of BYPASS) {
    if (!ways.some(w => w.id === id)) throw new Error("no way " + id);
    const i = Math.round(a / STEP), j = Math.round(b / STEP), pre = Math.round(EASE / STEP);
    const across = src => { const p = src[i], q = src[j], n = Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / STEP); return Array.from({ length: n - 1 }, (_, k) => p.map((v, c) => v + (q[c] - v) * (k + 1) / n)); };
    const mid = across(centre), all = [...centre.slice(0, i + 1), ...mid, ...centre.slice(j)], eased = soft(all, 20);
    // the joints are eased, so that the road does not bend in one point
    const from = i - pre, to = j + pre, now = eased.slice(from, i + 1 + mid.length + pre);
    const off = k => { const p = centre[k], q = nearest(line, p); return -q.d; }, d0 = off(from), d1 = off(to - 1);
    const path = now.map((p, k) => { const f = k / (now.length - 1), n = now[Math.min(k + 1, now.length - 1)], m = now[Math.max(k - 1, 0)], l = Math.hypot(n[0] - m[0], n[1] - m[1]), d = d0 + (d1 - d0) * f * f * (3 - 2 * f); return [p[0] + (n[1] - m[1]) / l * d, p[1] - (n[0] - m[0]) / l * d]; });
    const near = p => line.reduce((best, q, k) => { const e = Math.hypot(q[0] - p[0], q[1] - p[1]); return e < best[0] ? [e, k] : best; }, [1e9, 0])[1];
    cuts.push({ from, to, centre: now, lineFrom: near(path[0]), lineTo: near(path.at(-1)) + 1, line: path });
  }
  return cuts;
}
const splice = (list, cuts, key, from, to) => cuts.reduceRight((a, c) => [...a.slice(0, c[from]), ...c[key], ...a.slice(c[to])], list);

/* ── corners: entry, apex and exit as the atlas gives them ── */
const C = points("corners"), where = (line, q) => nearest(line, metres(q.location || q.line[0].map((v, k) => (v + q.line[1][k]) / 2))).s;
const CORNERS = [["Dunlop Curve", "right", 1, 1, "gravel"], ["Dunlop Chicane", "both", 2, 3, "gravel", 1], ["Esses", "both", 4, 5, "gravel", 1], ["Tertre Rouge", "right", 6, 6, "gravel", 1],
  ["First Chicane", "both", 7, 7, "asphalt", 1, 180], ["Second Chicane", "both", 8, 8, "asphalt", 1, 180], ["Mulsanne", "right", 9, 9, "gravel", 1], ["Indianapolis", "both", 10, 11, "gravel", 1],
  ["Arnage", "right", 12, 12, "gravel", 1], ["Porsche Curves", "both", 14, 15, "gravel", 1], ["Karting", "right", 16, 16, "gravel"], ["Corvette", "left", 17, 17, "gravel"], ["Ford Chicanes", "both", 18, 21, "gravel", 1]];
const corners = (line, chicanes) => CORNERS.filter(c => chicanes || !/^(First|Second)/.test(c[0])).map(([name, dir, a, b, run, board, end]) => {
  const from = where(line, C[a - 1].entry), apex = where(line, C[a - 1]), to = end ? from + end : where(line, C[b - 1].exit);      // those two are one number in the atlas, on their entry
  return { name, dir, from: Math.round(from), apex: Math.round(apex), to: Math.round(to), run, ...(board ? { board: true } : {}) };
});

/* ── buildings beside the road: [x, y, length, width, angle, kind], kind 0 house, 1 bigger, 2 hall ── */
const buildings = [];
for (const w of ways) if (w.tags.building && w.tags.building !== "grandstand" && w.coords.length > 4) {
  const p = w.coords.map(metres), area = Math.abs(p.reduce((v, q, i) => { const r = p[(i + 1) % p.length]; return v + q[0] * r[1] - r[0] * q[1]; }, 0)) / 2; if (area < 45) continue;
  let long = 0, angle = 0; for (let i = 0; i < p.length - 1; i++) { const l = Math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]); if (l > long) { long = l; angle = Math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0]); } }
  const c = Math.cos(angle), s = Math.sin(angle), u = p.map(q => q[0] * c + q[1] * s), v = p.map(q => q[1] * c - q[0] * s), [u0, u1, v0, v1] = [Math.min(...u), Math.max(...u), Math.min(...v), Math.max(...v)], cu = (u0 + u1) / 2, cv = (v0 + v1) / 2;
  const at = [cu * c - cv * s, cu * s + cv * c], q = nearest(middle, at), room = Math.abs(q.d);
  if (room > (area > 900 ? 190 : 125) || q.s > START - 330 || q.s < 420) continue;                     // round the pits the game has its own buildings
  buildings.push([+at[0].toFixed(1), +at[1].toFixed(1), +(u1 - u0).toFixed(1), +(v1 - v0).toFixed(1), +angle.toFixed(3), area > 700 ? 2 : area > 190 ? 1 : 0]);
}

/* ── write ── */
const round = a => a.map(p => p.map(v => +v.toFixed(2))), rows = a => JSON.stringify(a), centre = round(road());
const lineOf = centre => { const T = createTrack({ id: "x", centre }), L = racingLine(T), line = []; for (let s = 0; s < T.length - 2; s += STEP) { const i = Math.round(s / T.step) % T.n; line.push([T.x[i] + Math.sin(T.h[i]) * L.off[i], -(T.z[i] + Math.cos(T.h[i]) * L.off[i])]); } return round(line); };
const line = lineOf(centre), cuts = straighten(centre, line).map(c => ({ ...c, centre: round(c.centre), line: round(c.line) })), centre2 = splice(centre, cuts, "centre", "from", "to");
const start = c => Math.round(nearest(c, metres(points("layout_points").find(p => p.id === "start_finish").location)).s - 115 + 13000 + 1e5) % 1e5 - 13000;
const shift = c => { const len = createTrack({ id: "x", centre: c }).length; return Math.round(((start(c) % len) + len) % len); };
const list = c => c.map(q => "  " + JSON.stringify(q)).join(",\n"), head = (id, name) => `id: "${id}", name: ${JSON.stringify(name)}, circuit: "Circuit de la Sarthe", country: "France", theme: "sarthe", flying: {"back":170,"speed":50}`;
const NOTE = `// Source: github.com/tobi/track-atlas, measured from IGN BD ORTHO 2022 and LiDAR HD ((c) IGN, Licence Ouverte Etalab 2.0) and based on OpenStreetMap data
// ((c) OpenStreetMap contributors, ODbL 1.0: this file is a derived database under the same licence). Made by tools/make-lemans.mjs.`;
fs.writeFileSync("data/lemans.js", `// Circuit de la Sarthe, Le Mans: the 24 Hours lap with the two chicanes on the Mulsanne Straight.
${NOTE}
// centre: [x_m, y_m, width_right_m, width_left_m]; line: racing line [x_m, y_m]. Closed loops, no height data. The rest is explained in data/monza.js.
// buildings: [x_m, y_m, length_m, width_m, angle, kind (0 house, 1 bigger, 2 hall)].
export default {
${head("lemans", "Le Mans")}, startShift: ${shift(centre)}, variant: "Chicanes",
corners: [
${list(corners(centre, true))}
],
centre: ${rows(centre)},
line: ${rows(line)},
buildings: ${rows(buildings)}
};
`);
fs.writeFileSync("data/lemans-straight.js", `// Circuit de la Sarthe, Le Mans, without the two chicanes on the Mulsanne Straight: data/lemans.js with two stretches of road swapped.
${NOTE}
import lemans from "./lemans.js";
const cuts = [
${cuts.map(c => `  { from: ${c.from}, to: ${c.to}, centre: ${rows(c.centre)},\n    lineFrom: ${c.lineFrom}, lineTo: ${c.lineTo}, line: ${rows(c.line)} }`).join(",\n")}
];
const swap = (list, key, from, to) => cuts.reduceRight((a, c) => [...a.slice(0, c[from]), ...c[key], ...a.slice(c[to])], list);
export default {
...lemans, ${head("lemans-straight", "Le Mans, no chicanes")}, startShift: ${shift(centre2)}, variant: "No chicanes", variantOf: "lemans",
corners: [
${list(corners(centre2, false))}
],
centre: swap(lemans.centre, "centre", "from", "to"), line: swap(lemans.line, "line", "lineFrom", "lineTo")
};
`);
console.log(`${centre.length} and ${centre2.length} points, ${buildings.length} buildings, start at ${shift(centre)} and ${shift(centre2)}`);
