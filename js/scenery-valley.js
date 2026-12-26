// The Hungaroring: a dry, open, dusty bowl in high summer, a little after midday. Rounded hills of yellow grass and scrub
// all round, spectator banks, loose clumps of small trees and poplars, a white and glass pit building.
import { rng, lin, mul, light, Build, canvas, DAY } from "./scenery-kit.js";
const THREE = window.THREE;

const BASE = "#968d4c";                                   // the parched turf, on average
const TINT = [1, 0.99, 0.96];
const TRIM = ["#c2161d", "#f1f1ec", "#1f7a43"];           // the three colours painted on the buildings, unless a circuit has its own
const NAMES = [["VELOCE", "#c3151c", "#fff"], ["DUNAVA", "#f2f0e8", "#1c6b3c"], ["PUSZTA POWER", "#f4c414", "#7a1410"], ["MERIDIAN", "#111418", "#fff"], ["ZSIVAJ", "#1c6b3c", "#fff"],
  ["NOVA TYRES", "#f4c414", "#111"], ["KOBALT NINE", "#2350b8", "#fff"], ["AURORA", "#f2f0e8", "#14336b"], ["SZELLO AIR", "#2a8fd0", "#fff"], ["GARAGE GP", "#1b1b1f", "#ffc86a"]];

/* ── textures ── */
const turf = () => canvas(512, 512, g => {
  const R = rng(41);
  g.fillStyle = BASE; g.fillRect(0, 0, 512, 512);
  const tones = ["#a89a58", "#837f3e", "#b3a168", "#7b7a39", "#a08f4d", "#8f9146"];
  for (let k = 0; k < 2800; k++) { g.globalAlpha = 0.26; g.fillStyle = tones[(R() * tones.length) | 0]; const x = R() * 512, y = R() * 512, r = 2 + R() * R() * 24;
    for (const [dx, dy] of [[0, 0], [x < 40 ? 512 : -512, 0], [0, y < 40 ? 512 : -512]]) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * 0.7, 0, 0, 7); g.fill(); } }
}, true);

// four plants side by side, 256×512 each: round tree, broad olive-green tree, poplar, and a bush (in the lower half)
const foliage = () => canvas(1024, 512, g => {
  const R = rng(57);
  const leaves = (cx, cy, rx, ry, n, base, s) => {
    for (let k = 0; k < n; k++) {
      const a = R() * 6.283, q = Math.sqrt(R()), x = cx + Math.cos(a) * rx * q, y = cy + Math.sin(a) * ry * q;
      const lit = (-(x - cx) / rx * 0.35 - (y - cy) / ry * 0.85) * 0.5 + 0.5 + (R() - 0.5) * 0.5;    // high sun
      g.fillStyle = `hsl(${base[0] - lit * 14 + (R() - 0.5) * 9},${base[1] + lit * 6}%,${base[2] + lit * 20}%)`;
      g.beginPath(); g.ellipse(x, y, s * (0.6 + R() * 0.8), s * (0.45 + R() * 0.6), R() * 3, 0, 7); g.fill();
    }
  };
  const trunk = (x, top, w) => { g.fillStyle = "#5a4832"; g.fillRect(x - w / 2, top, w, 512 - top); g.fillStyle = "#86704e"; g.fillRect(x - w / 2, top, w * 0.35, 512 - top); };
  const crown = (ox, blobs, base) => { for (const [x, y, rx, ry] of blobs) { leaves(ox + x, y, rx * 0.82, ry * 0.82, 80, [base[0], base[1], base[2] - 7], 17); leaves(ox + x, y, rx, ry, 240, base, 7); } };
  trunk(128, 300, 22); crown(0, [[128, 210, 100, 130], [76, 270, 64, 80], [184, 262, 62, 82], [128, 130, 70, 74]], [84, 34, 20]);
  trunk(384, 320, 18); crown(256, [[128, 250, 112, 90], [70, 290, 58, 64], [190, 280, 56, 66], [128, 180, 82, 66]], [72, 26, 26]);
  trunk(640, 430, 16); crown(512, [[128, 110, 34, 92], [128, 220, 58, 120], [128, 340, 62, 110], [128, 420, 44, 66]], [92, 34, 19]);
  crown(768, [[128, 432, 108, 74], [70, 462, 58, 46], [188, 458, 60, 48], [128, 384, 62, 50]], [66, 36, 22]);
});

// white stuccoed garages and long glass, on dark steel
function facade(g) {
  g.fillStyle = "#eceae4"; g.fillRect(0, 832, 1024, 192);
  g.fillStyle = "#2a3a4c"; g.fillRect(0, 846, 1024, 62); g.fillStyle = "#7fa8cc"; g.fillRect(0, 846, 1024, 20); g.fillStyle = "#5b7f9f"; g.fillRect(0, 866, 1024, 10);
  for (let x = 0; x < 1024; x += 32) { g.fillStyle = "#eceae4"; g.fillRect(x, 846, 3, 62); }
  g.fillStyle = "#3a3f47"; g.fillRect(0, 908, 1024, 8);
  for (let x = 0; x < 1024; x += 128) {
    g.fillStyle = "#1d2127"; g.fillRect(x + 8, 938, 112, 86); g.fillStyle = "#333a43"; for (let y = 944; y < 976; y += 8) g.fillRect(x + 8, y, 112, 3);
    ["#c3151c", "#f4f2ea", "#1c7a44"].forEach((c, k) => { g.fillStyle = c; g.fillRect(x + 8 + k * 37.4, 924, 37.4, 10); });
    g.fillStyle = "#565d66"; g.fillRect(x, 916, 6, 108);
  }
}

// small white fair-weather clouds: how much cloud, on a tile laid flat above the circuit
const clouds = () => canvas(512, 512, g => {
  const R = rng(77);
  g.fillStyle = "#000"; g.fillRect(0, 0, 512, 512);
  for (let k = 0; k < 15; k++) {
    const cx = R() * 512, cy = R() * 512, size = 11 + R() * 19;
    for (let j = 0; j < 26; j++) {
      const x = cx + (R() - 0.5) * size * 3.4, y = cy + (R() - 0.5) * size * 1.7, r = size * (0.25 + R() * 0.5);
      for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) {
        const q = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
        q.addColorStop(0, "rgba(255,255,255,0.75)"); q.addColorStop(0.65, "rgba(255,255,255,0.5)"); q.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = q; g.fillRect(x + dx - r, y + dy - r, r * 2, r * 2);
      }
    }
  }
}, true, false);

export function dome() {
  const map = clouds(); map.anisotropy = 1;
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sun: { value: new THREE.Vector3(...DAY.sun).normalize() }, haze: { value: new THREE.Color(DAY.haze) }, map: { value: map } },
    vertexShader: "varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform vec3 sun, haze; uniform sampler2D map; varying vec3 vDir;
      void main() {
        vec3 d = normalize(vDir); float h = max(d.y, 0.0), s = max(dot(d, sun), 0.0);
        vec3 c = mix(haze, vec3(0.62, 0.77, 0.91), smoothstep(0.015, 0.16, h));
        c = mix(c, vec3(0.20, 0.47, 0.83), smoothstep(0.10, 0.62, h));
        c += vec3(0.16, 0.15, 0.11) * pow(s, 8.0) + vec3(0.3) * pow(s, 90.0) + smoothstep(0.9994, 0.9997, s);
        vec2 w = d.xz / (h + 0.14) * 0.23;
        float cl = smoothstep(0.24, 0.86, texture2D(map, w).r), under = cl - smoothstep(0.24, 0.86, texture2D(map, w * 1.03).r);
        vec3 white = mix(vec3(1.0, 0.99, 0.96), vec3(0.72, 0.77, 0.85), clamp(under * 1.4, 0.0, 1.0));
        c = mix(c, white, cl * smoothstep(0.035, 0.16, h));
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
  m.map = map;                                            // so that whoever disposes of the group finds it
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1500, 24, 14), m);
  mesh.renderOrder = -10; mesh.frustumCulled = false; mesh.name = "sky";
  return mesh;
}

/* ── the lie of the land ── */
// grass banks for spectators: [s0, s1, side]
const BANKS = [[610, 680, -1], [1100, 1210, 1], [2010, 2120, -1], [2700, 2780, -1], [3080, 3170, -1], [3740, 3850, 1]];
const BRIDGES = [1560, 3330];                             // a footbridge and an advertising arch
const smooth = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash2 = (i, j) => { const n = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return n - Math.floor(n); };
const vnoise = (x, z) => {
  const i = Math.floor(x), j = Math.floor(z), a = smooth(0, 1, x - i), b = smooth(0, 1, z - j);
  return (hash2(i, j) * (1 - a) + hash2(i + 1, j) * a) * (1 - b) + (hash2(i, j + 1) * (1 - a) + hash2(i + 1, j + 1) * a) * b;
};

/* ── spectator banks, with people sitting about on them: list of [s0, s1, side] ── */
export function spectators(K, R, list, wallOf, grass = "#6f7636", worn = "#c2aa74") {
  const { T, hi, chunkAt, at, clear } = K;
  const GRASS = lin(grass), WORN = lin(worn), SKIN = lin("#c99a76");
  const SHIRTS = ["#c8161d", "#f2f0e8", "#1c7a44", "#2350b8", "#f4c414", "#26282c", "#e8620f", "#c8161d", "#f2f0e8"].map(lin);
  // a low front, then grass terraces with trodden earth between them, a flat top and the back
  const PROFILE = [[3.5, 0], [4.5, 1.5], [8, 3], [9.5, 3.15], [13, 4.9], [14.5, 5.05], [18, 6.8], [19.5, 6.95], [22, 8.2], [26, 8.3], [36, 0]], TOP = PROFILE.length - 1;
  const rise = off => { let k = 0; while (k < TOP - 1 && PROFILE[k + 1][0] < off) k++; const [a0, y0] = PROFILE[k], [a1, y1] = PROFILE[k + 1]; return y0 + (y1 - y0) * (off - a0) / (a1 - a0); };
  for (const [a, b, side] of list) {
    const segs = Math.round((b - a) / 9), len = (b - a) / segs;
    let base_ = 0; for (let s = a; s <= b; s += 4) base_ = Math.max(base_, wallOf(s, side));
    const pt = (s, k) => at(s, side * (base_ + PROFILE[k][0]), PROFILE[k][1]);
    const ok = Array.from({ length: segs }, (_, q) => [0, 0.5, 1].every(u => PROFILE.every((_, k) => { const p = pt(a + (q + u) * len, k); return clear(p[0], p[2], 2.5); })));
    for (let q = 0; q < segs; q++) {
      if (!ok[q]) continue;
      const s0 = a + q * len, s1 = s0 + len, B = chunkAt(s0 + len / 2).solid, h = T.at(s0 + len / 2, 0).h, fx = -side * Math.sin(h), fz = -side * Math.cos(h);
      for (let k = 0; k < TOP; k++) {
        const up = PROFILE[k + 1][1] - PROFILE[k][1], run = PROFILE[k + 1][0] - PROFILE[k][0], m = Math.hypot(up, run);
        const flat = up / run < 0.2, col = light(k === TOP - 1 || flat ? WORN : q % 2 ? GRASS : mul(GRASS, 0.93), fx * up / m, run / m, fz * up / m);
        B.quad(pt(s0, k), pt(s1, k), pt(s1, k + 1), pt(s0, k + 1), mul(col, k ? 0.9 : 0.62));
      }
      for (const [s, show] of [[s0, !q || !ok[q - 1]], [s1, q === segs - 1 || !ok[q + 1]]]) {
        if (!show) continue;
        const col = mul(GRASS, 0.7), foot = k => at(s, side * (base_ + PROFILE[k][0]), 0);
        for (let k = 0; k < TOP; k++) B.quad(foot(k), foot(k + 1), pt(s, k + 1), pt(s, k), col);
      }
      for (let m = 0, people = hi ? 20 : 6; m < people; m++) {
        const u = R(), off = 5 + R() * 19, y = rise(off), s = s0 + u * len, p = at(s, side * (base_ + off), y);
        const along = [Math.cos(h) * 0.27, -Math.sin(h) * 0.27], col = SHIRTS[(R() * SHIRTS.length) | 0], tall = 0.62 + R() * 0.45;
        const person = (lo, hi_, wide, c) => B.quad([p[0] - along[0] * wide, p[1] + lo, p[2] - along[1] * wide], [p[0] + along[0] * wide, p[1] + lo, p[2] + along[1] * wide], [p[0] + along[0] * wide, p[1] + hi_, p[2] + along[1] * wide], [p[0] - along[0] * wide, p[1] + hi_, p[2] - along[1] * wide], c);
        person(-0.1, tall, 1, col); person(tall, tall + 0.3, 0.55, m % 5 ? SKIN : col);
      }
    }
  }
}

function land(K) {
  const { T, N, L, hi, group, mats, tex, chunkAt, wrap, idx, at, clear, splat, occupied, away, STANDS, PIT } = K, R = rng(1986), SUN = DAY.sun;
  const slope = Math.hypot(SUN[0], SUN[2]) / SUN[1];
  const RED = lin("#c2161d"), WHITE = lin("#f1efe8"), GREEN = lin("#1f7a43"), DARK = lin("#3a3d42");

  /* footprints of everything built, so that nothing is planted in it */
  const taken = [];
  const take = (s, d, r) => { const p = at(s, d); taken.push([p[0], p[2], r]); };
  const wallOf = (s, side) => (side > 0 ? T.wallR : T.wallL)[idx(Math.round(wrap(s) / T.step))];
  for (const [a, b, side] of STANDS) for (let s = a; s <= b; s += 7) take(s, side * (wallOf(s, side) + 9), 12);
  for (let s = PIT[0]; s <= PIT[1] + 24; s += 8) take(s, wallOf(s, 1) + 13, 15);
  for (const [a, b, side] of BANKS) for (let s = a; s <= b; s += 8) take(s, side * (wallOf(s, side) + 18), 18);
  for (const s of BRIDGES) for (const side of [1, -1]) take(s, side * (wallOf(s, side) + 4), 8);
  const built = (x, z, m) => taken.some(([a, b, r]) => (x - a) ** 2 + (z - b) ** 2 < (r + m) ** 2);

  /* heights: flat for 60 m beyond the barriers, so that no slope can reach them, then rolling up */
  let ax = 1e9, bx = -1e9, az = 1e9, bz = -1e9;
  for (let i = 0; i < N; i++) { ax = Math.min(ax, T.x[i]); bx = Math.max(bx, T.x[i]); az = Math.min(az, T.z[i]); bz = Math.max(bz, T.z[i]); }
  const cx = (ax + bx) / 2, cz = (az + bz) / 2, RIM = 1500, C = hi ? 54 : 70, n = Math.ceil(RIM * 2 / C) + 1;
  const poly = []; for (let i = 0; i < N; i += 8) poly.push([T.x[i], T.z[i]]);
  const inside = (x, z) => { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, zi] = poly[i], [xj, zj] = poly[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; };
  const height = (x, z) => {
    let e = 1e9; for (let i = 0; i < N; i += 4) { const q = (T.x[i] - x) ** 2 + (T.z[i] - z) ** 2; if (q < e * e) e = Math.max(0, Math.sqrt(q)); }
    e -= 34;                                              // the widest the barriers ever stand
    if (e < 60) return 0;
    const a = vnoise(x / 210 + 3, z / 210 + 7), b = vnoise(x / 420 + 11, z / 420 + 2), c = vnoise(x / 95, z / 95);
    if (inside(x, z)) return smooth(80, 260, e) * (4 + 16 * a);
    const r = Math.hypot(x - cx, z - cz);
    return (smooth(60, 230, e) * (13 + 44 * a * a + 6 * c) + smooth(260, 700, e) * (30 + 105 * b * b + 16 * c)) * (1 - smooth(RIM - 130, RIM, r));
  };
  const H = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) H[j * n + i] = height(cx - RIM + i * C, cz - RIM + j * C);
  // the height of the drawn surface (the same two triangles per square), so that trees sit on it
  const ground = (x, z) => {
    const u = (x - cx + RIM) / C, v = (z - cz + RIM) / C, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
    if (i < 0 || j < 0 || i >= n - 1 || j >= n - 1) return 0;
    const h00 = H[j * n + i], h10 = H[j * n + i + 1], h01 = H[(j + 1) * n + i], h11 = H[(j + 1) * n + i + 1];
    return a > b ? h00 + (h10 - h00) * a + (h11 - h10) * b : h00 + (h11 - h01) * a + (h01 - h00) * b;
  };

  /* the hills: one piece per sixth of the compass, textured like the flat ground so that their feet do not show */
  const base = lin(BASE), as = hex => { const c = lin(hex); return [c[0] / base[0] * TINT[0], c[1] / base[1] * TINT[1], c[2] / base[2] * TINT[2]]; };
  const FOOT = as(BASE), TAN = as("#a89550"), SCRUB = as("#6c7236"), WOOD = as("#465429"), PALE = as("#bfab72");
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const sectors = Array.from({ length: 6 }, () => new Build());
  const sector = (x, z) => sectors[Math.floor((Math.atan2(z - cz, x - cx) + Math.PI) / (Math.PI * 2) * 6) % 6];
  const flat = 0.62 + 0.5 * SUN[1], relief = (nx, ny, nz) => (0.62 + 0.5 * Math.max(0, nx * SUN[0] + ny * SUN[1] + nz * SUN[2])) / flat;
  const woods = (x, z) => vnoise(x / 150 + 31, z / 150 + 17) * 0.7 + vnoise(x / 52, z / 52) * 0.3;
  const vertex = (B, i, j) => {
    const x = cx - RIM + i * C, z = cz - RIM + j * C, h = H[j * n + i], h_ = (a, b) => H[Math.min(n - 1, Math.max(0, b)) * n + Math.min(n - 1, Math.max(0, a))];
    const gx = (h_(i + 1, j) - h_(i - 1, j)) / (2 * C), gz = (h_(i, j + 1) - h_(i, j - 1)) / (2 * C), len = Math.hypot(gx, 1, gz);
    const up = smooth(0.5, 9, h), w = woods(x, z), t = vnoise(x / 80 + 5, z / 80 + 9);
    let col = mix(TAN, PALE, smooth(0.55, 0.85, t));
    col = mix(col, SCRUB, smooth(0.4, 0.55, w)); col = mix(col, WOOD, smooth(0.56, 0.7, w));
    col = mix(FOOT, col, up);
    return B.v(x, h > 0 ? h : -0.4, z, mul(col, 1 + (relief(-gx / len, 1 / len, -gz / len) - 1) * 1.5), (x - cx + 3000) / 56, (3000 - (z - cz)) / 56);
  };
  for (let j = 0; j < n - 1; j++) for (let i = 0; i < n - 1; i++) {
    if (Math.max(H[j * n + i], H[j * n + i + 1], H[(j + 1) * n + i], H[(j + 1) * n + i + 1]) < 0.3) continue;
    const B = sector(cx - RIM + (i + 0.5) * C, cz - RIM + (j + 0.5) * C);
    const a = vertex(B, i, j), b = vertex(B, i + 1, j), c = vertex(B, i + 1, j + 1), d = vertex(B, i, j + 1);
    B.i.push(a, c, b, a, d, c);
  }
  // dark tree patches on the slopes: low domes, six faces each; on a computer (K.groves) real clumps of trees in the same places
  const groves = [];
  const CANOPY = [as("#46542a"), as("#56602f"), as("#3e4d2a"), as("#676a33")];
  for (let k = 0, made = 0, want = hi ? 1500 : 380; k < 40000 && made < want; k++) {
    const x = cx + (R() - 0.5) * RIM * 2, z = cz + (R() - 0.5) * RIM * 2, w = woods(x, z), h = ground(x, z);
    if (h < 2.5 || w < 0.5 && R() > 0.05 || Math.hypot(x - cx, z - cz) > RIM - 90) continue;
    made++;
    const B = sector(x, z), r = 3.5 + R() * R() * 6.5, top = r * (0.8 + R() * 0.5), col = CANOPY[(R() * 4) | 0], turn = R() * 6;
    if (K.groves) { groves.push([x, z, r]); continue; }
    const ring = Array.from({ length: 6 }, (_, q) => { const a = turn + q * 1.047, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; return [px, ground(px, pz) + 0.1, pz, a]; });
    const apex = B.v(x, h + top, z, mul(col, 1.3), x / 9, z / 9);
    const low = ring.map(([px, py, pz, a]) => B.v(px, py, pz, mul(col, 0.95 * relief(Math.cos(a) * 0.7, 0.7, Math.sin(a) * 0.7)), px / 9, pz / 9));
    for (let q = 0; q < 6; q++) B.i.push(apex, low[(q + 1) % 6], low[q]);
  }
  const hillMat = new THREE.MeshBasicMaterial({ map: tex.turf, vertexColors: true, toneMapped: false });
  sectors.forEach((B, i) => { const m = B.mesh(hillMat, "hills" + i, -2); if (m) group.add(m); });

  /* planting */
  const nearest = (x, z) => { let best = 1e18, bi = 0; for (let i = 0; i < N; i += 12) { const d = (T.x[i] - x) ** 2 + (T.z[i] - z) ** 2; if (d < best) { best = d; bi = i; } } return bi * T.step; };
  const TINTS = [[1.12, 1.08, 0.9], [1.3, 1.18, 0.86], [0.96, 1.0, 0.92], [1.42, 1.22, 0.8]];
  function plant(B, x, z, y, h, w, kind, cast) {
    const u0 = kind / 4 + 0.002, u1 = (kind + 1) / 4 - 0.002, v0 = 0.002, v1 = kind === 3 ? 0.5 : 0.998;
    const tint = TINTS[(R() * 4) | 0], low = mul(tint, 0.66), yaw = R() * 3.14;
    for (let k = 0; k < 2; k++) {
      const a = yaw + k * Math.PI / 2, dx = Math.cos(a) * w / 2, dz = Math.sin(a) * w / 2;
      B.quad([x - dx, y - 0.25, z - dz], [x + dx, y - 0.25, z + dz], [x + dx, y + h, z + dz], [x - dx, y + h, z - dz], tint, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], [low, low, tint, tint]);
    }
    if (cast) { const reach = h * 0.55 * slope, r = w * (kind === 2 ? 0.22 : 0.38); splat(x + away[0] * reach, z + away[1] * reach, r, r, 0.85); }
  }
  const bush = (B, x, z, y, cast) => { const h = 1.1 + R() * 1.5; plant(B, x, z, y, h, h * (1.3 + R() * 0.5), 3, cast); };
  const round = (B, x, z, y, cast) => { const h = 4.5 + R() * 4; plant(B, x, z, y, h, h * (0.62 + R() * 0.2), R() < 0.5 ? 0 : 1, cast); };
  const poplar = (B, x, z, y, cast) => { const h = 13 + R() * 7; plant(B, x, z, y, h, h * 0.46, 2, cast); };
  if (groves.length) {
    const G = rng(52), stands = Array.from({ length: 6 }, () => new Build());
    for (const [x, z, r] of groves) for (let k = 0, m = 2 + r * 0.45 | 0; k < m; k++) {
      const a = G() * 6.28, d = Math.sqrt(G()) * r * 1.15, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d, h = 4.5 + G() * 5 + r * 0.25, w = h * (0.8 + G() * 0.35), yaw = G() * 3.14, y = ground(px, pz) - 0.6, kind = G() < 0.55 ? 0 : 1;
      const tint = mul(TINTS[(G() * 4) | 0], 0.66 + G() * 0.16), low = mul(tint, 0.6), u0 = kind / 4 + 0.002, u1 = (kind + 1) / 4 - 0.002, S = stands[Math.floor((Math.atan2(z - cz, x - cx) + Math.PI) / (Math.PI * 2) * 6) % 6];
      for (let q = 0; q < 2; q++) { const b = yaw + q * 1.571, dx = Math.cos(b) * w / 2, dz = Math.sin(b) * w / 2; S.quad([px - dx, y, pz - dz], [px + dx, y, pz + dz], [px + dx, y + h, pz + dz], [px - dx, y + h, pz - dz], tint, [[u0, 0.002], [u1, 0.002], [u1, 0.998], [u0, 0.998]], [low, low, tint, tint]); }
    }
    stands.forEach((B, i) => { const m = B.mesh(mats.trees, "grove" + i, 1); if (m) group.add(m); });
  }
  // along the barriers: scrub in patches, the odd small tree
  for (const side of [1, -1]) for (let s = R() * 9, k = 0; s < L; s += 6 + R() * 7, k++) {
    if (occupied(s, side) || vnoise(s / 60, side * 3.5) < 0.42) continue;
    const tall = R() < 0.1, off = side * (wallOf(s, side) + (tall ? 8 + R() * 12 : 2.2 + R() * 8)), p = at(s, off);
    if ((!hi && k % 2) || !clear(p[0], p[2], tall ? 4 : 1.6) || built(p[0], p[2], 2)) continue;
    (tall ? round : bush)(chunkAt(s).trees, p[0], p[2], 0, true);
  }
  // loose clumps over the open ground and up the lower slopes, and here and there a row of poplars
  const step = hi ? 52 : 80;
  for (let z = az - 260; z < bz + 260; z += step) for (let x = ax - 260; x < bx + 260; x += step) {
    const px = x + R() * step, pz = z + R() * step, pick = R();
    if (pick > 0.56 || !clear(px, pz, 9)) continue;
    const s = nearest(px, pz), B = chunkAt(s).trees, row = pick < 0.07, a = R() * 3.14;
    for (let k = 0, m = row ? 4 + (R() * 4 | 0) : 3 + (R() * 6 | 0); k < m; k++) {
      const qx = row ? px + Math.cos(a) * k * 5.5 : px + (R() - 0.5) * 26, qz = row ? pz + Math.sin(a) * k * 5.5 : pz + (R() - 0.5) * 26;
      if (!clear(qx, qz, 6) || built(qx, qz, 3)) continue;
      (row ? poplar : R() < 0.5 ? round : bush)(B, qx, qz, ground(qx, qz), clear(qx, qz, 40) === false);
    }
  }

  spectators(K, R, BANKS, wallOf);

  /* pennants behind the barriers */
  for (let s = 45, k = 0; s < L; s += 85, k++) {
    const side = k % 2 ? 1 : -1, p = at(s, side * (wallOf(s, side) + 2.4));
    if (occupied(s, side) || built(p[0], p[2], 0) || !clear(p[0], p[2], 1.4)) continue;
    const B = chunkAt(s).solid, h = T.at(s, 0).h, col = [RED, WHITE, GREEN][k % 3], tip = [p[0] + Math.cos(h) * 1.9, 5.6, p[2] - Math.sin(h) * 1.9];
    B.box(p[0], 3.2, p[2], 0.12, 6.4, 0.12, h, DARK);
    B.quad([p[0], 4.9, p[2]], tip, tip, [p[0], 6.35, p[2]], col);
  }
}

/* ── pit building: two white floors, a glazed box set back above, a thin wing of a roof, and a slim timing tower ── */
export function pit(K, { FACADE, CROWD, TITLE }) {
  const { T, hi, chunkAt, wrap, idx, at, headingAt, splat, away, PIT } = K;
  const WHITE = lin("#f1f1ec"), STEEL = lin("#3b4149"), GLASS = lin("#4f7699"), CONCRETE = lin("#b4afa4");
  let base = 0; for (let s = PIT[0]; s <= PIT[1]; s += 4) base = Math.max(base, T.wallR[idx(Math.round(wrap(s) / T.step))]);
  const segs = Math.round((PIT[1] - PIT[0]) / 20), len = (PIT[1] - PIT[0]) / segs;
  for (let k = 0; k < segs; k++) {
    const s = PIT[0] + k * len, e = s + len, m = s + len / 2, c = chunkAt(m), h = headingAt(m), n = [-Math.sin(h), 0, -Math.cos(h)], B = c.solid;
    const P = (u, off, y) => at(u, base + off, y), [u0, v0, u1, v1] = FACADE, front = (a, b, off, y0, y1, col) => B.quad(P(a, off, y0), P(b, off, y0), P(b, off, y1), P(a, off, y1), col);
    const slab = (a, b, o0, o1, y0, y1, col) => B.quad(P(a, o0, y0), P(b, o0, y0), P(b, o1, y1), P(a, o1, y1), col);
    slab(s, e, 0.8, 9, 0.02, 0.02, lin("#5d5e62"));                                       // pit lane
    slab(s, e, 3.4, 3.6, 0.03, 0.03, lin("#e4e2da"));
    c.signs.quad(P(e, 9, 0), P(s, 9, 0), P(s, 9, 7.4), P(e, 9, 7.4), [1, 1, 1], [[u0, v0], [u0 + (u1 - u0) * 0.5, v0], [u0 + (u1 - u0) * 0.5, v1], [u0, v1]]);
    front(s, e, 8.7, 7.4, 8.1, light(WHITE, ...n));
    slab(s, e, 8.7, 20, 8.1, 8.1, light(CONCRETE, 0, 1, 0));
    front(s, e, 12, 8.1, 11.4, light(GLASS, ...n));
    for (let q = 0; q < 4; q++) front(s + q * len / 4, s + q * len / 4 + 0.25, 11.95, 8.1, 11.4, light(WHITE, ...n));
    front(s, e, 11.9, 9.6, 9.75, light(WHITE, ...n));
    slab(s, e, 6.2, 22, 11.3, 13.3, light(WHITE, 0, 1, 0));                                // the wing
    slab(s, e, 6.2, 22, 11.0, 13.0, mul(CONCRETE, 0.62));
    front(s, e, 6.2, 11.0, 11.32, light(lin((K.trim || TRIM)[k % 3]), ...n));
    front(s, e, 20, 0, 12.8, mul(CONCRETE, 0.75));
    const post = P(s, 8.2, 0); B.box(post[0], 5.55, post[2], 0.2, 11.1, 0.2, h, STEEL);
    if (hi) { const [a0, b0, a1, b1] = CROWD; c.signs.quad(P(e, 9, 8.1), P(s, 9, 8.1), P(s, 9.6, 9.0), P(e, 9.6, 9.0), [1, 1, 1], [[a0, b0], [a0 + (a1 - a0) * 0.6, b0], [a0 + (a1 - a0) * 0.6, b0 + (b1 - b0) * 0.14], [a0, b0 + (b1 - b0) * 0.14]]); }
    for (const [u, show] of [[s, k === 0], [e, k === segs - 1]]) if (show) { B.quad(P(u, 9, 0), P(u, 20, 0), P(u, 20, 8.1), P(u, 9, 8.1), mul(WHITE, 0.82)); B.quad(P(u, 12, 8.1), P(u, 20, 8.1), P(u, 20, 12.6), P(u, 12, 11.4), mul(GLASS, 0.8)); }
    const p = P(m, 13, 0); splat(p[0] + away[0] * 6, p[2] + away[1] * 6, 11, 11, 0.85);
  }
  // the tower: a dark glass shaft, a wide white disc of a deck, the circuit's name facing the grid
  const s = PIT[1] + 14, c = chunkAt(s), p = at(s, base + 14), h = headingAt(s), B = c.solid;
  B.box(p[0], 11, p[2], 3.6, 22, 3.6, h, STEEL);
  for (const y of [6, 10, 14]) B.box(p[0], y, p[2], 4, 0.3, 4, h, WHITE);
  B.box(p[0], 21, p[2], 11, 0.5, 11, h, WHITE, true); B.box(p[0], 22.6, p[2], 8, 2.7, 8, h, GLASS); B.box(p[0], 24.3, p[2], 12, 0.6, 12, h, WHITE, true); B.box(p[0], 27, p[2], 0.25, 5, 0.25, h, STEEL);
  const [u0, v0, u1, v1] = TITLE, uv = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]];
  // one face to the track, one to the cars coming down the straight
  const a = at(s + 4, base + 8), b = at(s - 4, base + 8);
  c.signs.quad([a[0], 16.2, a[2]], [b[0], 16.2, b[2]], [b[0], 19.5, b[2]], [a[0], 19.5, a[2]], [1, 1, 1], uv);
  const q = at(s - 2.1, base + 8.5), r = at(s - 2.1, base + 17.5);
  c.signs.quad([q[0], 16.2, q[2]], [r[0], 16.2, r[2]], [r[0], 19.9, r[2]], [q[0], 19.9, q[2]], [1, 1, 1], uv);
}

/* ── a covered footbridge and an advertising arch, both well over 6 m clear ── */
export function footbridge(K, { TITLE, BANNERS }, list = BRIDGES) {
  const { T, chunkAt, wrap, idx, at, headingAt, splat, away } = K;
  const WHITE = lin("#f1f1ec"), STEEL = lin("#8d959d"), DARK = lin("#30343a"), RED = lin((K.trim || TRIM)[0]), GREEN = lin((K.trim || TRIM)[2]);
  list.forEach((s, which) => {
    const i = idx(Math.round(wrap(s) / T.step)), h = headingAt(s), c = chunkAt(s), B = c.solid, deck = which === 0;
    const l = -(T.wallL[i] + 1.8), r = T.wallR[i] + 1.8, mid = at(s, (l + r) / 2), wide = r - l;
    for (const d of [l, r]) {
      const p = at(s, d), side = Math.sign(d);
      B.box(p[0], deck ? 4.9 : 4.3, p[2], deck ? 2 : 0.7, deck ? 9.8 : 8.6, deck ? 2 : 0.7, h, deck ? WHITE : DARK);
      if (deck) { const q = at(s, d + side * 1.02); B.box(q[0], 4.9, q[2], 1.2, 8.4, 0.1, h, lin("#4f7699")); B.box(p[0], 10, p[2], 2.6, 0.3, 2.6, h, side > 0 ? RED : GREEN, true); }
    }
    B.box(mid[0], 6.75, mid[2], deck ? 2.4 : 0.6, 0.35, wide, h, deck ? STEEL : DARK, true);
    B.box(mid[0], 8.85, mid[2], deck ? 2.6 : 0.6, 0.22, wide, h, deck ? WHITE : DARK, true);
    // banners on both faces, each read from the side it faces
    const n = Math.max(2, Math.round(wide / 8)), w = (wide - 1.6) / n;
    for (const [off, flip] of [[deck ? -1.22 : -0.32, false], [deck ? 1.22 : 0.32, true]]) for (let k = 0; k < n; k++) {
      const d0 = l + 0.8 + (flip ? (k + 1) : k) * w, d1 = l + 0.8 + (flip ? k : k + 1) * w, a = at(s + off, d0), b = at(s + off, d1);
      const [u0, v0, u1, v1] = !deck && k === (n >> 1) ? TITLE : BANNERS[(k * 3 + which * 2 + (flip ? 1 : 0)) % BANNERS.length];
      c.signs.quad([a[0], 6.95, a[2]], [b[0], 6.95, b[2]], [b[0], 8.72, b[2]], [a[0], 8.72, a[2]], [1, 1, 1], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]);
    }
    for (let d = l; d <= r; d += 3) { const p = at(s, d); splat(p[0] + away[0] * 4.5, p[2] + away[1] * 4.5, deck ? 3.5 : 2, deck ? 3.5 : 2, 0.9); }
  });
}

export const VALLEY = {
  sun: [-0.3, 0.86, 0.41],                                // high, a little west of south
  haze: "#e2dccb",
  sky: [0.6, 0.62, 0.72], direct: [0.66, 0.6, 0.46],
  names: NAMES, cap: "#f2f0e8", facade, turf, foliage, dome,
  shirts: ["#b8262a", "#e8e4da", "#e8e4da", "#e8e4da", "#2f6e4a", "#3a5a96", "#d8b23a", "#55565c", "#77797d", "#b8262a", "#a9c4dc"],
  seed: 2024, chunks: 16,
  stands: [[-205, -55, -1], [-35, 115, -1], [135, 255, -1], [500, 570, -1], [1010, 1070, 1], [3420, 3490, -1], [4050, 4150, -1]],
  pitSpan: [-118, 232], bridge: -1e4, marks: [],
  colours: { road: "#77726c", line: "#e9e6dc", red: "#cc2a22", white: "#ece9e0", green: "#3d8250", grass: "#958e4e", grass2: "#958e4e", runoff: "#98918a", gravel: "#b7a47f", forest: BASE },
  tint: TINT,
  fog: hi => hi ? [260, 2500] : [200, 1900], view: hi => hi ? 800 : 560,
  lamp: ["#fff2dc", 1.35], fill: ["#bcd8ff", "#8c7c56", 0.5],
  land, pit, footbridge,
};
