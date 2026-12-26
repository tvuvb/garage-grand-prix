// Le Mans: a public road through pine woods, past houses and halls, on a clear June afternoon. The stands, footbridges and buildings stand
// where the real ones do (data/lemans.js); the woods follow the real ones roughly.
import { rng, lin, mul, light, Build, canvas, DAY } from "./scenery-kit.js";
import { spectators, dome, pit, footbridge } from "./scenery-valley.js";
const THREE = window.THREE;

const BASE = "#64753a";                                   // the grass, on average
const TRIM = ["#c3151c", "#f1f1ec", "#1f4ea1"];           // red, white and blue
const NAMES = [["NOVA TYRES", "#f4c414", "#111"], ["VELOCE", "#c3151c", "#fff"], ["AURORA", "#f2f0e8", "#14336b"], ["MERIDIAN", "#111418", "#fff"], ["HUISNE", "#1f4ea1", "#fff"],
  ["ENDURO 24", "#f2f0e8", "#c3151c"], ["PHARE BLANC", "#1c2a4a", "#f4d03f"], ["LOIR AIR", "#2a8fd0", "#fff"], ["ZEFIRO", "#e8620f", "#fff"], ["GARAGE GP", "#1b1b1f", "#ffc86a"]];

/* ── textures ── */
const turf = () => canvas(512, 512, g => {
  const R = rng(61);
  g.fillStyle = BASE; g.fillRect(0, 0, 512, 512);
  const tones = ["#586b31", "#728243", "#7d8748", "#50632d", "#6b7a3c"];
  for (let k = 0; k < 2600; k++) { g.globalAlpha = 0.24; g.fillStyle = tones[(R() * 5) | 0]; const x = R() * 512, y = R() * 512, r = 2 + R() * R() * 26;
    for (const [dx, dy] of [[0, 0], [x < 40 ? 512 : -512, 0], [0, y < 40 ? 512 : -512]]) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * 0.7, 0, 0, 7); g.fill(); } }
}, true);

// four plants side by side (256×512 each: maritime pine, oak, plane tree, hedge) over a strip of pine wood (1024×256)
const foliage = () => canvas(1024, 768, g => {
  const R = rng(83);
  const leaves = (cx, cy, rx, ry, n, base, s) => {
    for (let k = 0; k < n; k++) {
      const a = R() * 6.283, q = Math.sqrt(R()), x = cx + Math.cos(a) * rx * q, y = cy + Math.sin(a) * ry * q;
      const lit = (-(x - cx) / rx * 0.45 - (y - cy) / ry * 0.8) * 0.5 + 0.5 + (R() - 0.5) * 0.5;
      g.fillStyle = `hsl(${base[0] - lit * 14 + (R() - 0.5) * 9},${base[1] + lit * 8}%,${base[2] + lit * 18}%)`;
      g.beginPath(); g.ellipse(x, y, s * (0.6 + R() * 0.8), s * (0.45 + R() * 0.6), R() * 3, 0, 7); g.fill();
    }
  };
  const trunk = (x, top, w, dark = "#5a4030", pale = "#94694a") => { g.fillStyle = dark; g.fillRect(x - w / 2, top, w, 512 - top); g.fillStyle = pale; g.fillRect(x - w / 2, top, w * 0.4, 512 - top); };
  const crown = (ox, blobs, base) => { for (const [x, y, rx, ry] of blobs) { leaves(ox + x, y, rx * 0.82, ry * 0.82, 80, [base[0], base[1], base[2] - 6], 16); leaves(ox + x, y, rx, ry, 240, base, 7); } };
  trunk(128, 110, 15); crown(0, [[128, 70, 58, 56], [84, 126, 52, 38], [174, 134, 54, 40], [122, 176, 66, 34], [158, 214, 36, 20]], [112, 30, 15]);
  trunk(384, 300, 22, "#4a3a28", "#6a543a"); crown(256, [[128, 160, 96, 120], [72, 250, 62, 80], [186, 244, 62, 84], [128, 310, 84, 70], [128, 90, 62, 66]], [98, 38, 17]);
  trunk(640, 330, 18, "#6a604c", "#a59a80"); crown(512, [[128, 120, 60, 106], [128, 230, 84, 110], [104, 320, 66, 72], [156, 326, 62, 68]], [90, 40, 20]);
  crown(768, [[128, 420, 116, 84], [70, 380, 54, 58], [186, 372, 58, 62], [128, 340, 62, 54]], [92, 36, 17]);
  // the wood: pine crowns over bare trunks and dark undergrowth
  for (let x = 0; x <= 1024; x += 13) { g.fillStyle = R() < 0.5 ? "#3f3024" : "#57412f"; g.fillRect(x + R() * 8, 600, 3 + R() * 3, 168); }
  for (let x = 0; x <= 1024; x += 26) {
    const top = 540 + R() * 50, base = [110 + R() * 12, 28, 12 + R() * 5];
    leaves(x, top + 40, 26 + R() * 14, 36 + R() * 18, 130, base, 8); leaves(x + 13, top + 78, 30, 26, 70, [base[0], 28, 10], 9);
    leaves(x, 752, 34, 40 + R() * 26, 90, [96, 30, 11], 9);
  }
  g.fillStyle = "#1c2914"; g.fillRect(0, 740, 1024, 28);
});

// garages with glazed boxes above, white and pale grey
function facade(g) {
  g.fillStyle = "#eef0f0"; g.fillRect(0, 832, 1024, 192);
  g.fillStyle = "#24384f"; g.fillRect(0, 844, 1024, 62); g.fillStyle = "#86a9c6"; g.fillRect(0, 844, 1024, 18); g.fillStyle = "#597a98"; g.fillRect(0, 862, 1024, 10);
  for (let x = 0; x < 1024; x += 43) { g.fillStyle = "#eef0f0"; g.fillRect(x, 844, 4, 62); }
  for (let x = 0; x < 1024; x += 128) {
    g.fillStyle = "#1d2127"; g.fillRect(x + 8, 936, 112, 88); g.fillStyle = "#333a43"; for (let y = 942; y < 974; y += 8) g.fillRect(x + 8, y, 112, 3);
    g.fillStyle = "#1f4ea1"; g.fillRect(x + 8, 914, 112, 18); g.fillStyle = "#fff"; g.font = "900 15px Arial"; g.fillText(String(1 + x / 128), x + 64, 924);
    g.fillStyle = "#9aa1a8"; g.fillRect(x, 912, 6, 112);
  }
}

/* ── where things are ── */
// how much wood stands beside the lap, 0 open .. 1 dense: [lap metres, left, right], in between it changes evenly
const WOOD = [[0, 0.05, 0], [620, 0.3, 0.1], [1240, 0.4, 0.4], [1400, 0.8, 0.6], [1880, 0.85, 0.45], [2250, 0.55, 0.5], [3000, 0.4, 0.45], [3900, 0.6, 0.6], [4500, 0.5, 0.55], [5500, 0.75, 0.8], [6300, 0.95, 0.95],
  [7500, 0.9, 0.85], [7760, 0.45, 0.8], [8000, 1, 1], [9550, 1, 0.9], [10200, 0.85, 0.75], [10500, 0.45, 0.4], [11300, 0.25, 0.2], [12500, 0.2, 0.3], [13100, 0.3, 0.1], [13400, 0.05, 0], [14000, 0.05, 0]];
function wood(s, side) {
  let k = 1; while (k < WOOD.length - 1 && WOOD[k][0] < s) k++;
  const a = WOOD[k - 1], b = WOOD[k], t = Math.min(1, Math.max(0, (s - a[0]) / (b[0] - a[0]))), c = side > 0 ? 2 : 1; return a[c] + (b[c] - a[c]) * t;
}
// spectator banks: [corner, metres from its start, to, side]
const BANKS = [["Dunlop Chicane", 130, 190, -1], ["Tertre Rouge", -75, 0, -1], ["Mulsanne", -70, 30, -1], ["Indianapolis", 150, 230, 1], ["Arnage", -70, 25, -1], ["Porsche Curves", 60, 200, -1], ["Corvette", -20, 90, 1], ["Ford Chicanes", -330, -230, -1]];
const BRIDGE = 1041, WHEEL = [1140, 150];                 // the tyre you drive through, and the big wheel of the funfair
const corner = (T, name) => T.corners.find(c => c.name === name);
// the stretches that are public road the rest of the year: a dashed line down the middle and no hoardings
function country(T) {
  const at = n => corner(T, n), list = [[at("Tertre Rouge").to + 110, at("Mulsanne").from - 160], [at("Mulsanne").to + 90, at("Indianapolis").from - 130], [at("Arnage").to + 90, at("Porsche Curves").from - 330]];
  const holes = T.corners.filter(c => /^(First|Second)/.test(c.name)).map(c => [c.from - 90, c.to + 90]);
  return s => list.some(([a, b]) => s > a && s < b) && !holes.some(([a, b]) => s > a && s < b);
}

function land(K) {
  const { T, N, L, hi, group, mats, chunkAt, wrap, idx, at, headingAt, clear, splat, occupied, away, STANDS, PIT } = K, R = rng(1923), SUN = DAY.sun;
  const slope = Math.hypot(SUN[0], SUN[2]) / SUN[1], WHITE = lin("#efeee8");
  const wallOf = (s, side) => (side > 0 ? T.wallR : T.wallL)[idx(Math.round(wrap(s) / T.step))];
  const banks = BANKS.map(([name, a, b, side]) => { const c = corner(T, name); return [c.from + a, c.from + b, side]; });
  const bridges = [corner(T, "Ford Chicanes").from - 208, corner(T, "Arnage").from - 150];

  /* what is built, so that nothing is planted in it */
  const taken = [], take = (x, z, r) => taken.push([x, z, r]), beside = (s, d, r) => { const p = at(s, d); take(p[0], p[2], r); };
  for (const [a, b, side] of STANDS) for (let s = a; s <= b; s += 7) beside(s, side * (wallOf(s, side) + 9), 12);
  for (let s = PIT[0]; s <= PIT[1] + 24; s += 8) beside(s, wallOf(s, 1) + 13, 16);
  for (const [a, b, side] of banks) for (let s = a; s <= b; s += 8) beside(s, side * (wallOf(s, side) + 18), 19);
  for (const s of [...bridges, BRIDGE]) for (const side of [1, -1]) beside(s, side * (wallOf(s, side) + 4), 9);
  const wheel = at(...WHEEL); take(wheel[0], wheel[2], 34);
  const nearest = (x, z) => { let best = 1e18, bi = 0; for (let i = 0; i < N; i += 12) { const d = (T.x[i] - x) ** 2 + (T.z[i] - z) ** 2; if (d < best) { best = d; bi = i; } } return bi * T.step; };

  /* houses, sheds and halls */
  const WALLS = ["#ebe3d2", "#f0ede4", "#dccfb8", "#e6dccb"].map(lin), ROOFS = ["#565c68", "#4c525e", "#a65f42", "#8f5440"].map(lin), HALLS = ["#d5d9db", "#8d99a3", "#c9c3b6", "#46586e"].map(lin), GLASS = lin("#33414e");
  for (const [x, y, len, wid, angle, kind] of T.buildings || []) {
    const z = -y, c = Math.cos(angle), s = Math.sin(angle), P = (u, v, h) => [x + c * u + s * v, h, z - s * u + c * v], a = len / 2, b = wid / 2;      // u along, v to its right
    let free = true; for (let u = -1; u <= 1 && free; u += 2 / Math.ceil(len / 12)) for (const v of [-1, 0, 1]) { const p = P(u * a, v * b, 0); if (!clear(p[0], p[2], 3.5) || taken.some(([q, r, m]) => m !== -1 && (p[0] - q) ** 2 + (p[2] - r) ** 2 < (m - 3) ** 2)) { free = false; break; } }
    if (!free) continue;
    const B = chunkAt(nearest(x, z)).solid, side = [s, 0, c], end = [c, 0, -s], neg = n => n.map(v => -v);
    const box = (h, col) => { for (const [p, q, n] of [[P(-a, b, 0), P(a, b, 0), side], [P(a, -b, 0), P(-a, -b, 0), neg(side)], [P(a, b, 0), P(a, -b, 0), end], [P(-a, -b, 0), P(-a, b, 0), neg(end)]]) B.quad(p, q, [q[0], h, q[2]], [p[0], h, p[2]], light(col, ...n)); };
    const windows = (h0, h1, every, wide) => { for (let u = -a + every / 2; u < a - wide; u += every) for (const v of [1, -1]) B.quad(P(u, v * (b + 0.05), h0), P(u + wide, v * (b + 0.05), h0), P(u + wide, v * (b + 0.05), h1), P(u, v * (b + 0.05), h1), GLASS); };
    if (kind === 2) {
      const h = 7 + R() * 2.5, col = HALLS[(R() * 4) | 0]; box(h, col); B.quad(P(-a, b, h), P(a, b, h), P(a, -b, h), P(-a, -b, h), light(HALLS[0], 0, 1, 0)); windows(1, 3.6, 9, 6);
      const band = lin(TRIM[(R() * 3) | 0]); for (const v of [1, -1]) { B.quad(P(-a, v * (b + 0.06), h - 1.1), P(a, v * (b + 0.06), h - 1.1), P(a, v * (b + 0.06), h), P(-a, v * (b + 0.06), h), band); B.quad(P(v * (a + 0.06), -b, h - 1.1), P(v * (a + 0.06), b, h - 1.1), P(v * (a + 0.06), b, h), P(v * (a + 0.06), -b, h), band); }
      for (let u = -b + 4; u < b - 6; u += 9) for (const v of [1, -1]) B.quad(P(v * (a + 0.05), u, 1), P(v * (a + 0.05), u + 6, 1), P(v * (a + 0.05), u + 6, 3.6), P(v * (a + 0.05), u, 3.6), GLASS);
    } else {
      const h = kind ? 5.4 : 3.1 + (R() < 0.4 ? 2.2 : 0), top = h + Math.min(b, 5) * 0.85, e = 0.45, col = WALLS[(R() * 4) | 0], roof = ROOFS[(R() * 4) | 0], k = 1 / Math.hypot(1, 0.85);
      box(h, col);
      for (const v of [1, -1]) B.quad(P(-a - e, v * (b + e), h - 0.25), P(a + e, v * (b + e), h - 0.25), P(a + e, 0, top), P(-a - e, 0, top), light(roof, side[0] * v * 0.85 * k, k, side[2] * v * 0.85 * k));
      for (const u of [1, -1]) B.quad(P(u * a, b, h), P(u * a, -b, h), P(u * a, 0, top - 0.2), P(u * a, 0, top - 0.2), light(col, ...(u > 0 ? end : neg(end))));
      windows(0.9, 2.2, 3.6, 1.2); if (h > 4.5) windows(3.5, 4.7, 3.6, 1.2);
    }
    take(x, z, Math.min(Math.hypot(a, b), 24) + 1.5); if (Math.hypot(a, b) > 24) for (let u = -a; u <= a; u += 14) { const p = P(u, 0, 0); take(p[0], p[2], b + 3); }
  }
  const cells = new Map(); for (const t of taken) for (let i = Math.floor((t[0] - t[2] - 4) / 50); i <= (t[0] + t[2] + 4) / 50; i++) for (let j = Math.floor((t[1] - t[2] - 4) / 50); j <= (t[1] + t[2] + 4) / 50; j++) { const k = i + "," + j; (cells.get(k) || cells.set(k, []).get(k)).push(t); }
  const built = (x, z, m) => (cells.get(Math.floor(x / 50) + "," + Math.floor(z / 50)) || []).some(([a, b, r]) => (x - a) ** 2 + (z - b) ** 2 < (r + m) ** 2);

  /* planting: 0 maritime pine, 1 oak, 2 plane tree, 3 hedge */
  const TINTS = [[1.08, 1.06, 0.92], [1.0, 1.0, 0.94], [1.22, 1.14, 0.88], [0.86, 0.9, 0.86]];
  function plant(B, x, z, h, w, kind, cast) {
    const u0 = kind / 4 + 0.002, u1 = (kind + 1) / 4 - 0.002, v0 = 1 / 3 + 0.002, v1 = kind === 3 ? 0.62 : 0.999, tint = TINTS[(R() * 4) | 0], low = mul(tint, 0.66), yaw = R() * 3.14;
    for (let k = 0; k < 2; k++) {
      const a = yaw + k * Math.PI / 2, dx = Math.cos(a) * w / 2, dz = Math.sin(a) * w / 2;
      B.quad([x - dx, -0.2, z - dz], [x + dx, -0.2, z + dz], [x + dx, h, z + dz], [x - dx, h, z - dz], tint, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], [low, low, tint, tint]);
    }
    if (cast) { const reach = h * 0.7 * slope; for (let k = 0; k < 4; k++) { const r = w * (0.16 + R() * 0.14); splat(x + away[0] * reach + (R() - 0.5) * w * 0.7, z + away[1] * reach + (R() - 0.5) * w * 0.7, r, r, 0.45 + R() * 0.4); } }
  }
  const tall = (B, x, z, cast, pines) => { const pine = R() < pines, h = pine ? 13 + R() * 8 : 9 + R() * 8; plant(B, x, z, h, h * (pine ? 0.46 : 0.62), pine ? 0 : R() < 0.6 ? 1 : 2, cast); };
  // rows behind both barriers: [metres beyond the rail, spread, spacing, casts shade]
  const rows = [[4.5, 3.5, 7, true], [12, 9, 8, true]]; if (hi) rows.push([26, 18, 9, false]);
  for (const side of [1, -1]) {
    for (const [off, spread, gap, cast] of rows) for (let s = R() * gap; s < L; s += gap * (0.75 + R() * 0.5)) {
      const w = wood(s, side); if (occupied(s, side) || R() > w * w * 1.15) continue;
      const p = at(s, side * (wallOf(s, side) + off + R() * spread)); if (clear(p[0], p[2], 3.6) && !built(p[0], p[2], 2.5)) tall(chunkAt(s).trees, p[0], p[2], cast, 0.35 + w * 0.45);
    }
    for (let s = R() * 9; s < L; s += (hi ? 5 : 11) * (0.7 + R() * 0.8)) {                                  // hedges and undergrowth, in patches
      if (occupied(s, side) || Math.sin(s / 47 + side) + Math.sin(s / 19) * 0.6 < 0.1) continue;
      const p = at(s, side * (wallOf(s, side) + 2.4 + R() * 2)), h = 1.4 + R() * 1.6; if (clear(p[0], p[2], 1.5) && !built(p[0], p[2], 1)) plant(chunkAt(s).trees, p[0], p[2], h, h * 1.7, 3, false);
    }
    // the wood behind, as a wall of trunks and crowns
    for (let s = 0; s < L; s += 26) {
      if (occupied(s, side) || wood(s, side) < 0.42) continue;
      const off = side * (wallOf(s, side) + (hi ? 46 : 28) + R() * 8), a = at(s - 2, off), b = at(s + 29, off), m = [(a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2];
      if ([a, b, m].some(p => !clear(p[0], p[2], 22) || built(p[0], p[2], 3))) continue;
      const h = 15 + R() * 6, u = R() * 0.5, c = TINTS[(R() * 4) | 0];
      chunkAt(s).trees.quad([a[0], -0.5, a[2]], [b[0], -0.5, b[2]], [b[0], h, b[2]], [a[0], h, a[2]], mul(c, 0.95), [[u, 0.004], [u + 0.45, 0.004], [u + 0.45, 0.33], [u, 0.33]]);
    }
  }
  // fields beyond: single trees, clumps, and the edges of other woods
  let ax = 1e9, bx = -1e9, az = 1e9, bz = -1e9; for (let i = 0; i < N; i++) { ax = Math.min(ax, T.x[i]); bx = Math.max(bx, T.x[i]); az = Math.min(az, T.z[i]); bz = Math.max(bz, T.z[i]); }
  const step = hi ? 74 : 110;
  for (let z = az - 320; z < bz + 320; z += step) for (let x = ax - 320; x < bx + 320; x += step) {
    const px = x + R() * step, pz = z + R() * step, pick = R(); if (!clear(px, pz, 30) || built(px, pz, 4)) continue;
    const s = nearest(px, pz), B = chunkAt(s).trees; if (Math.hypot(px - T.x[idx(Math.round(s / T.step))], pz - T.z[idx(Math.round(s / T.step))]) > 520) continue;
    if (pick < 0.42) {
      const a = R() * 3.14, l = 24 + R() * 22, q = [[-1, 0], [1, 0]].map(([k]) => [px + Math.cos(a) * l * k, pz + Math.sin(a) * l * k]); if (q.some(p => !clear(p[0], p[1], 26) || built(p[0], p[1], 3))) continue;
      const h = 12 + R() * 8, u = R() * 0.4, w = l / 45;
      B.quad([q[0][0], -0.5, q[0][1]], [q[1][0], -0.5, q[1][1]], [q[1][0], h, q[1][1]], [q[0][0], h, q[0][1]], mul(TINTS[(R() * 4) | 0], 0.95), [[u, 0.004], [u + w * 0.6, 0.004], [u + w * 0.6, 0.33], [u, 0.33]]);
    } else if (pick < 0.7) for (let k = 0, m = 2 + (R() * 4 | 0); k < m; k++) { const qx = px + (R() - 0.5) * 30, qz = pz + (R() - 0.5) * 30; if (clear(qx, qz, 8) && !built(qx, qz, 3)) tall(B, qx, qz, false, 0.35); }
  }

  spectators(K, rng(24), banks, wallOf, "#66763a", "#a99a6c");

  /* the dashed line of the public road: 3 m of paint, 10 m of nothing */
  const paint = new Build(), open = country(T), col = lin("#dcdad2");
  for (let s = 0; s < L - 4; s += 13) if (open(s) && open(s + 3)) paint.quad(at(s, -0.09, 0.006), at(s + 3, -0.09, 0.006), at(s + 3, 0.09, 0.006), at(s, 0.09, 0.006), col);
  const dashes = paint.mesh(K.mat({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), "dashes"); if (dashes) group.add(dashes);

  tyre(K); funfair(K, wheel);
  K.bridges = bridges;
}

/* ── half a giant tyre over the road ── */
function tyre(K) {
  const { T, chunkAt, wrap, idx, headingAt, splat, away } = K, s = BRIDGE, i = idx(Math.round(wrap(s) / T.step)), h = headingAt(s), c = chunkAt(s), B = c.solid;
  const l = -(T.wallL[i] + 1.6), r = T.wallR[i] + 1.6, mid = T.at(s, (l + r) / 2), half = (r - l) / 2, N = 26, THICK = 3.2;
  const fx = Math.cos(h), fz = -Math.sin(h), rx = Math.sin(h), rz = Math.cos(h), P = (a, across, y) => [mid.x + fx * a + rx * across, y, mid.z + fz * a + rz * across];
  // rings from the inside out: [half width, height]
  const inner = [half, 9.6], rim = [half + 1, 11], wall = [half + 3.6, 15], tread = [half + 5, 16.6], YELLOW = lin("#f2c313"), BLACK = lin("#1b1c1f"), GREY = lin("#c9ccce");
  const on = ([a, b], k) => { const t = Math.PI * k / N; return [-Math.cos(t) * a, Math.sin(t) * b]; };
  for (let k = 0; k < N; k++) {
    for (const q of [-1, 1]) {
      const n = [fx * q, 0, fz * q];
      for (const [A, Z, col] of [[inner, rim, GREY], [rim, wall, YELLOW], [wall, tread, BLACK]]) { const a = on(A, k), b = on(A, k + 1), d = on(Z, k + 1), e = on(Z, k); B.quad(P(q * THICK, ...a), P(q * THICK, ...b), P(q * THICK, ...d), P(q * THICK, ...e), light(col, ...n)); }
    }
    const a = on(tread, k), b = on(tread, k + 1), d = on(inner, k), e = on(inner, k + 1), t = Math.PI * (k + 0.5) / N, nx = -Math.cos(t), ny = Math.sin(t);
    B.quad(P(-THICK, ...a), P(-THICK, ...b), P(THICK, ...b), P(THICK, ...a), light(k % 2 ? BLACK : mul(BLACK, 2), rx * nx, ny, rz * nx)); B.quad(P(-THICK, ...d), P(-THICK, ...e), P(THICK, ...e), P(THICK, ...d), mul(GREY, 0.5));
  }
  const [u0, v0, u1, v1] = K.banner(0);                       // the name on its crown, both ways
  for (const q of [-1, 1]) { const e = q * (THICK + 0.05), w = -7.5 * q; c.signs.quad(P(e, -w, 11.4), P(e, w, 11.4), P(e, w, 14.2), P(e, -w, 14.2), [1, 1, 1], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]); }
  for (let d = -half; d <= half; d += 3) { const p = P(0, d, 0); splat(p[0] + away[0] * 7, p[2] + away[1] * 7, 5, 5, 0.9); }
}

/* ── the big wheel ── */
function funfair(K, [x, , z]) {
  const B = K.chunkAt(WHEEL[0]).solid, WHITE = lin("#eceff1"), COL = ["#c3151c", "#f4c414", "#1f4ea1", "#1f8a5a"].map(lin), y = 27, r = 23, h = 0.5, dx = Math.cos(h), dz = -Math.sin(h), n = [Math.sin(h), 0, Math.cos(h)], P = (a, q, o = 0) => [x + dx * Math.cos(a) * q + n[0] * o, y + Math.sin(a) * q, z + dz * Math.cos(a) * q + n[2] * o];
  const bar = (a, b, w, col) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), ex = (b[0] - a[0]) / l * dx + (b[2] - a[2]) / l * dz, ey = (b[1] - a[1]) / l, px = -ey * dx * w, py = ex * w, pz = -ey * dz * w; B.quad([a[0] - px, a[1] - py, a[2] - pz], [b[0] - px, b[1] - py, b[2] - pz], [b[0] + px, b[1] + py, b[2] + pz], [a[0] + px, a[1] + py, a[2] + pz], col); };
  for (let k = 0; k < 24; k++) { const a = k / 24 * 6.283, b = (k + 1) / 24 * 6.283; for (const o of [-1.2, 1.2]) { bar(P(a, r, o), P(b, r, o), 0.22, WHITE); if (k % 2) bar(P(a, 0, o), P(a, r, o), 0.1, WHITE); } const p = P(a, r + 0.4); B.box(p[0], p[1] - 1.4, p[2], 1.9, 1.9, 1.9, h, COL[k % 4], true); }
  for (const o of [-2.4, 2.4]) for (const q of [-1, 1]) bar([x + n[0] * o, y, z + n[2] * o], [x + dx * q * 12 + n[0] * o * 1.6, 0, z + dz * q * 12 + n[2] * o * 1.6], 0.45, WHITE);
}

export const SARTHE = {
  sun: [-0.6, 0.63, 0.49],                                // half past four, from the south-west
  haze: "#d9e1e4",
  sky: [0.58, 0.61, 0.72], direct: [0.78, 0.69, 0.48],
  title: "LE MANS", flag: ["#1f4ea1", "#fff", "#c3151c"], trim: TRIM, rail: ["#e9e7df", "#1f4ea1", "#e9e7df", "#1f4ea1"],
  names: NAMES, cap: "#f2f0e8", facade, turf, foliage, dome,
  shirts: ["#c8161d", "#f2f0e8", "#1f4ea1", "#26282c", "#f2f0e8", "#3a5a96", "#d8b23a", "#55565c", "#77797d", "#1c7a44", "#a9c4dc"],
  seed: 1906, chunks: 56, shadeStep: 3, longRows: true, openStands: true, ground: 10000, mown: 0.6,
  // the real stands, first those opposite the pits
  stands: [[-300, -200, -1], [-52, 168, -1, "main"], [186, 296, -1, "main"], [306, 390, -1], [398, 460, -1], [486, 600, -1], [902, 1020, -1], [1104, 1236, -1], [1251, 1291, -1], [1589, 1619, -1]],
  pitSpan: [-88, 246], bridge: -1e4, marks: ["Dunlop Curve"],
  colours: { road: "#6c6a68", line: "#e9e7df", red: "#cc2a22", white: "#ece9e0", green: "#2c5fae", grass: BASE, grass2: "#5d6e36", runoff: "#8c8a88", gravel: "#c3ad84", forest: "#454f2b" },
  tint: [1, 1, 1],
  fog: hi => hi ? [220, 1150] : [170, 780], view: hi => (hi ? 1150 : 780) + 20,
  lamp: ["#fff0d2", 1.35], fill: ["#c0d8fb", "#5b6040", 0.5],
  wood, quiet: K => country(K.T), land, pit,
  footbridge: (K, signs) => footbridge(K, signs, K.bridges),
};
