// The scenery round a circuit: Monza in the royal park, late on a September afternoon (theme "park"), the Hungaroring
// in its dry bowl of hills on a summer midday (theme "valley", the parts of its own in scenery-valley.js), or Le Mans among its pines on a
// June afternoon (theme "sarthe", in scenery-sarthe.js). Everything static is built once and baked into vertex colours
// (unlit materials, no shadow maps), in chunks along the lap so the camera only pays for what it can see.
// Per chunk: ground ribbon · solid parts · signs and crowds · trees · forest floor.
import { rng, lin, mul, light, Build, canvas, DAY, setDay } from "./scenery-kit.js";
import { VALLEY } from "./scenery-valley.js";
import { SARTHE } from "./scenery-sarthe.js";
import { buildStand } from "./scenery-stand.js";
const THREE = window.THREE;

/* ── textures, all drawn here ── */
// fine grain for asphalt, gravel and turf; mean brightness 0.88
const grain = () => canvas(256, 256, g => {
  const R = rng(3), img = g.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = 224 + (R() - 0.5) * 56 + (R() < 0.012 ? 30 : 0); img.data.set([v, v, v, 255], i * 4); }
  g.putImageData(img, 0, 0);
  for (let k = 0; k < 160; k++) { g.fillStyle = R() < 0.5 ? "rgba(0,0,0,0.045)" : "rgba(255,255,255,0.06)"; g.beginPath(); g.ellipse(R() * 256, R() * 256, 4 + R() * 14, 3 + R() * 9, R() * 3, 0, 7); g.fill(); }
}, true, false);
// the park floor out to the horizon: patchy grass, mown in bands
const turf = () => canvas(512, 512, g => {
  const R = rng(9);
  g.fillStyle = "#56662f"; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "rgba(255,255,190,0.045)"; for (let y = 0; y < 512; y += 128) g.fillRect(0, y, 512, 64);
  const tones = ["#475826", "#67753a", "#77783f", "#3f5024", "#5f6c2e"];
  for (let k = 0; k < 2600; k++) { g.globalAlpha = 0.22; g.fillStyle = tones[(R() * 5) | 0]; const x = R() * 512, y = R() * 512, r = 2 + R() * R() * 26;
    for (const [dx, dy] of [[0, 0], [x < 40 ? 512 : -512, 0], [0, y < 40 ? 512 : -512]]) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * 0.7, 0, 0, 7); g.fill(); } }
}, true);

// trees: four kinds side by side (256×512 each) over a strip of dense tree line (1024×256)
const KINDS = 4;
const foliage = () => canvas(1024, 768, g => {
  const R = rng(21);
  const leaves = (cx, cy, rx, ry, n, base, s) => {
    for (let k = 0; k < n; k++) {
      const a = R() * 6.283, q = Math.sqrt(R()), x = cx + Math.cos(a) * rx * q, y = cy + Math.sin(a) * ry * q;
      const lit = (-(x - cx) / rx * 0.55 - (y - cy) / ry * 0.75) * 0.5 + 0.5 + (R() - 0.5) * 0.5;    // sun from upper left
      g.fillStyle = `hsl(${base[0] - lit * 16 + (R() - 0.5) * 10},${base[1] + lit * 8}%,${base[2] + lit * 19}%)`;
      g.beginPath(); g.ellipse(x, y, s * (0.6 + R() * 0.8), s * (0.45 + R() * 0.6), R() * 3, 0, 7); g.fill();
    }
  };
  const trunk = (x, top, w) => { g.fillStyle = "#4a3a28"; g.fillRect(x - w / 2, top, w, 512 - top); g.fillStyle = "#6a543a"; g.fillRect(x - w / 2, top, w * 0.35, 512 - top); };
  const crown = (ox, blobs, base) => { for (const [x, y, rx, ry] of blobs) { leaves(ox + x, y, rx * 0.82, ry * 0.82, 90, [base[0], base[1], base[2] - 7], 17); leaves(ox + x, y, rx, ry, 260, base, 7); } };
  trunk(128, 300, 22); crown(0, [[128, 150, 92, 120], [70, 240, 66, 82], [186, 236, 64, 86], [128, 300, 88, 76], [128, 90, 62, 70]], [98, 38, 17]);       // oak
  trunk(384, 330, 18); crown(256, [[128, 120, 58, 108], [128, 230, 80, 112], [110, 330, 68, 78], [152, 340, 62, 70]], [88, 40, 19]);                          // lime
  trunk(640, 190, 20); crown(512, [[128, 130, 118, 64], [70, 170, 66, 44], [190, 165, 62, 46], [128, 90, 84, 46]], [122, 30, 15]);                            // stone pine
  trunk(896, 420, 16); crown(768, [[128, 390, 118, 110], [80, 300, 70, 80], [176, 280, 72, 90], [128, 210, 66, 84]], [80, 36, 18]);                          // hornbeam, full to the ground
  // tree line for the distance
  for (let x = 0; x <= 1024; x += 30) {
    const h = 90 + R() * 130, base = [88 + R() * 36, 30, 14 + R() * 5];
    leaves(x, 768 - h * 0.55, 30 + R() * 16, h * 0.45, 120, base, 8); leaves(x, 768 - h * 0.2, 36, h * 0.25, 60, base, 10);
  }
  g.fillStyle = "#1d2a14"; g.fillRect(0, 724, 1024, 44);
});

// hoardings, brake boards, crowd and pit façade on one sheet; every name is made up
const SPONSORS = [["VELOCE", "#c3151c", "#fff"], ["AURORA", "#f2f0e8", "#14336b"], ["PONTE ROSSO", "#14336b", "#f4d03f"], ["MERIDIAN", "#111418", "#fff"], ["CIELO AIR", "#2a8fd0", "#fff"],
  ["NOVA TYRES", "#f4c414", "#111"], ["PARCO VERDE", "#1c6b3c", "#fff"], ["ALTAMAR", "#f2f0e8", "#c3151c"], ["ZEFIRO", "#e8620f", "#fff"], ["GARAGE GP", "#1b1b1f", "#ffc86a"]];
const RECT = (x, y, w, h) => [x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024];   // u0 v0 u1 v1
const BANNERS = SPONSORS.map((n, i) => RECT((i % 2) * 512 + 2, ((i / 2) | 0) * 96 + 2, 508, 92));
const BOARDS = [RECT(0, 482, 156, 156), RECT(160, 482, 156, 156), RECT(320, 482, 156, 156)], MARSHAL = RECT(482, 482, 156, 156), TITLE = RECT(642, 482, 380, 156);
const CROWD = RECT(0, 642, 1024, 188), FACADE = RECT(0, 834, 1024, 188);
const signs = (look, title) => canvas(1024, 1024, g => {
  const R = rng(5);
  g.textAlign = "center"; g.textBaseline = "middle";
  look.names.forEach(([text, bg, fg], i) => {
    const x = (i % 2) * 512, y = ((i / 2) | 0) * 96;
    g.fillStyle = bg; g.fillRect(x, y, 512, 96); g.fillStyle = fg; g.fillRect(x + 14, y + 80, 484, 6);
    g.font = "italic 900 58px 'Arial Black',Arial,sans-serif"; g.fillText(text, x + 256, y + 46, 470);
  });
  ["150", "100", "50"].forEach((t, i) => { g.fillStyle = "#f4f2ea"; g.fillRect(i * 160, 480, 160, 160); g.fillStyle = "#111"; g.fillRect(i * 160 + 6, 486, 148, 148); g.fillStyle = "#f4f2ea"; g.fillRect(i * 160 + 14, 494, 132, 132); g.fillStyle = "#111"; g.font = `900 ${i < 2 ? 78 : 96}px Arial,sans-serif`; g.fillText(t, i * 160 + 80, 566, 128); });
  g.fillStyle = "#f07d12"; g.fillRect(480, 480, 160, 160); g.fillStyle = "#fff"; g.font = "900 110px Arial"; g.fillText("M", 560, 566);
  g.fillStyle = "#15171c"; g.fillRect(640, 480, 384, 160); g.fillStyle = "#fff"; g.font = "italic 900 84px 'Arial Black',Arial"; g.fillText(title, 832, 552, 350); (look.flag || ["#1c8a4a", "#fff", "#c3151c"]).forEach((c, i) => { g.fillStyle = c; g.fillRect(660 + i * 116, 610, 116, 12); });
  // crowd: rows of heads and shoulders
  g.fillStyle = "#3b3a3d"; g.fillRect(0, 640, 1024, 192);
  const shirts = look.shirts;
  for (let row = 0; row < 8; row++) for (let x = 4; x < 1024; x += 11) {
    const y = 648 + row * 23 + R() * 5; if (R() < 0.07) continue;
    g.fillStyle = shirts[(R() * shirts.length) | 0]; g.fillRect(x - 5, y + 6, 10, 13);
    g.fillStyle = R() < 0.3 ? look.cap : R() < 0.5 ? "#4a3526" : "#c99a76"; g.beginPath(); g.arc(x, y + 3, 4, 0, 7); g.fill();
  }
  for (let row = 0; row < 8; row++) { g.fillStyle = "rgba(20,20,26,0.45)"; g.fillRect(0, 667 + row * 23 - 6, 1024, 5); }
  g.fillStyle = "rgba(20,20,26,0.6)"; for (let x = 120; x < 1024; x += 256) g.fillRect(x, 640, 12, 192);   // stair aisles
  look.facade(g, R);
});

/* ── Monza: the royal park ── */
function parkFacade(g) {
  // pit façade: garages below, glazed boxes above
  g.fillStyle = "#d8d5cc"; g.fillRect(0, 832, 1024, 192);
  for (let x = 0; x < 1024; x += 128) {
    g.fillStyle = "#23262b"; g.fillRect(x + 10, 932, 108, 90); g.fillStyle = "#3a3f47"; for (let y = 936; y < 966; y += 7) g.fillRect(x + 10, y, 108, 2);
    g.fillStyle = "#c3151c"; g.fillRect(x + 10, 916, 108, 14);
    g.fillStyle = "#35506b"; g.fillRect(x + 6, 850, 116, 52); g.fillStyle = "#7d9ab4"; g.fillRect(x + 6, 850, 116, 16);
    g.fillStyle = "#d8d5cc"; for (let k = 1; k < 4; k++) g.fillRect(x + 6 + k * 29, 850, 3, 52);
  }
}

/* ── sky ── */
function parkSky() {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sun: { value: new THREE.Vector3(...DAY.sun).normalize() }, haze: { value: new THREE.Color(DAY.haze) } },
    vertexShader: "varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform vec3 sun, haze; varying vec3 vDir;
      void main() {
        vec3 d = normalize(vDir); float h = max(d.y, 0.0), s = max(dot(d, sun), 0.0);
        vec3 c = mix(haze, vec3(0.70, 0.77, 0.86), smoothstep(0.02, 0.19, h));
        c = mix(c, vec3(0.31, 0.48, 0.77), smoothstep(0.14, 0.75, h));
        c += vec3(0.30, 0.19, 0.06) * pow(s, 6.0) + vec3(0.35, 0.28, 0.17) * pow(s, 60.0) + smoothstep(0.99935, 0.99965, s);
        vec2 w = d.xz / (h + 0.12);                                       // thin high streaks, on a flat ceiling
        float cl = sin(w.x * 1.3 + sin(w.y * 2.1) * 1.6) * sin(w.y * 3.7 + sin(w.x * 0.9) * 2.0) + 0.4 * sin(w.x * 4.3 + w.y * 6.1);
        c = mix(c, vec3(1.0, 0.92, 0.80), smoothstep(0.4, 1.3, cl) * 0.4 * smoothstep(0.03, 0.14, h) * (1.0 - smoothstep(0.35, 0.7, h)));
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1500, 24, 14), m);
  dome.renderOrder = -10; dome.frustumCulled = false; dome.name = "sky";
  return dome;
}

// what makes a circuit's surroundings: Monza here, the Hungaroring in scenery-valley.js
const PARK = {
  sun: [-0.79, 0.48, 0.38],                             // towards the sun: low, west-south-west
  haze: "#e8d6b6",                                      // horizon and fog colour, as seen (r149 applies fog after encoding)
  sky: [0.56, 0.57, 0.68], direct: [1.04, 0.8, 0.4],    // baked daylight: sky fill, plus what the sun adds
  names: SPONSORS, cap: "#c8161d", facade: parkFacade, turf, foliage, dome: parkSky,
  shirts: ["#b5141b", "#b5141b", "#c92a24", "#9c1016", "#c8161d", "#d8d4ca", "#1d3f7e", "#d9ab12", "#2a2a2e", "#55565c", "#77797d"],
  seed: 1922, chunks: 24,
  // places taken by buildings and the bridge: [s0, s1, side (+1 right, -1 left)]
  stands: [[-330, -190, -1], [-170, -20, -1, "main"], [0, 160, -1, "main"], [548, 612, -1], [1868, 1935, -1], [3585, 3650, -1], [4990, 5090, -1], [5102, 5170, -1]],
  pitSpan: [-300, 130], bridge: 3050, marks: ["Lesmo 2"],   // heavy braking that has no boards
  colours: { road: "#66625f", line: "#e4e2da", red: "#c5241f", white: "#e8e5dc", green: "#2f7a48", grass: "#707c33", grass2: "#66732f", runoff: "#87807a", gravel: "#ccae7c", forest: "#3d4a22" },
  tint: [0.92, 0.9, 0.82],                              // of the endless ground
  fog: hi => [hi ? 140 : 100, hi ? 900 : 650], view: hi => (hi ? 900 : 650) + 20,
  lamp: ["#ffd6a0", 1.25], fill: ["#c4d8f8", "#55503c", 0.45],
};

const THEMES = { valley: VALLEY, sarthe: SARTHE };       // circuits with land, pits and bridges of their own; the rest is the park

export function createScenery(track, { quality = 1, groves = false } = {}) {
  const T = track, N = T.n, L = T.length, hi = quality > 0, V = THEMES[T.theme] || null, Q = V || PARK, R = rng(Q.seed);
  setDay(Q);                                            // nothing of the last circuit's light is left over
  const SUN = DAY.sun, STANDS = Q.stands, PIT = Q.pitSpan, BRIDGE = Q.bridge, CHUNKS = Q.chunks;
  const group = new THREE.Group(); group.name = V ? T.id : "monza";
  const mat = o => new THREE.MeshBasicMaterial(Object.assign({ vertexColors: true, toneMapped: false }, o));
  const tex = { grain: grain(), turf: Q.turf(), foliage: Q.foliage(), signs: signs(Q, Q.title || T.name.toUpperCase()) };
  const mats = {
    ribbon: mat({ map: tex.grain }), solid: mat({ side: THREE.DoubleSide }), signs: mat({ map: tex.signs }),
    trees: mat({ map: tex.foliage, alphaTest: 0.45, side: THREE.DoubleSide }),
    floor: mat({ map: tex.grain, depthWrite: false }),
  };
  const chunkLen = L / CHUNKS;
  const chunks = Array.from({ length: CHUNKS }, () => ({ ribbon: new Build(), solid: new Build(), signs: new Build(), trees: new Build(), floor: new Build() }));
  const wrap = s => ((s % L) + L) % L, idx = i => ((i % N) + N) % N;
  const chunkAt = s => chunks[Math.min(CHUNKS - 1, (wrap(s) / chunkLen) | 0)];
  const tmp = {};
  // world point at lap distance s, offset d to the right
  const at = (s, d, y = 0) => { const q = T.at(s, d, tmp); return [q.x, y, q.z]; };
  const headingAt = s => T.at(s, 0, tmp).h;

  /* nearest distance to any part of the lap, for keeping things off the track */
  const CELL = 40, hash = new Map();
  for (let i = 0; i < N; i += 2) { const k = `${Math.floor(T.x[i] / CELL)},${Math.floor(T.z[i] / CELL)}`; (hash.get(k) || hash.set(k, []).get(k)).push(i); }
  // is (x,z) at least `margin` beyond the barrier of every stretch nearby?
  function clear(x, z, margin) {
    const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
    for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (const i of hash.get(`${cx + a},${cz + b}`) || []) {
      const dx = x - T.x[i], dz = z - T.z[i], d = dx * Math.sin(T.h[i]) + dz * Math.cos(T.h[i]);
      const need = (d > 0 ? T.wallR[i] : T.wallL[i]) + margin;
      if (dx * dx + dz * dz < need * need) return false;
    }
    return true;
  }

  const inSpan = (s, a, b) => wrap(s - a) <= b - a;
  const occupied = (s, side) => STANDS.some(([a, b, sd]) => sd === side && inSpan(s, a - 8, b + 8)) || side > 0 && inSpan(s, PIT[0] - 10, PIT[1] + 10);
  const bridge = (() => { const h = headingAt(BRIDGE), p = at(BRIDGE, 0); return { h, x: p[0], z: p[2], fx: Math.cos(h), fz: -Math.sin(h), rx: Math.sin(h), rz: Math.cos(h) }; })();
  const nearBanking = (x, z) => { const dx = x - bridge.x, dz = z - bridge.z; return Math.abs(dx * bridge.fx + dz * bridge.fz) < 17 && Math.abs(dx * bridge.rx + dz * bridge.rz) < 150; };

  /* ── soft shade cast on the ground, on a grid ── */
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (let i = 0; i < N; i++) { x0 = Math.min(x0, T.x[i]); x1 = Math.max(x1, T.x[i]); z0 = Math.min(z0, T.z[i]); z1 = Math.max(z1, T.z[i]); }
  x0 -= 120; z0 -= 120; x1 += 120; z1 += 120;
  const G = Q.shadeStep || 2, gw = Math.ceil((x1 - x0) / G), gh = Math.ceil((z1 - z0) / G), shade = new Float32Array(gw * gh);
  const sunLen = Math.hypot(SUN[0], SUN[2]), away = [-SUN[0] / sunLen, -SUN[2] / sunLen], slope = sunLen / SUN[1];
  function splat(x, z, rx, rz, a) {
    for (let j = Math.floor((z - rz - z0) / G); j <= (z + rz - z0) / G; j++) for (let i = Math.floor((x - rx - x0) / G); i <= (x + rx - x0) / G; i++) {
      if (i < 0 || j < 0 || i >= gw || j >= gh) continue;
      const dx = (x0 + i * G - x) / rx, dz = (z0 + j * G - z) / rz, q = 1 - dx * dx - dz * dz;
      if (q > 0) shade[j * gw + i] = Math.min(1, shade[j * gw + i] + a * Math.min(1, q * 2));
    }
  }
  const shadeAt = (x, z) => {
    const u = (x - x0) / G, v = (z - z0) / G, i = u | 0, j = v | 0, a = u - i, b = v - j;
    if (i < 0 || j < 0 || i >= gw - 1 || j >= gh - 1) return 0;
    const k = j * gw + i;
    return (shade[k] * (1 - a) + shade[k + 1] * a) * (1 - b) + (shade[k + gw] * (1 - a) + shade[k + gw + 1] * a) * b;
  };
  const shaded = (c, x, z) => { const q = shadeAt(x, z); return [c[0] * (1 - q * 0.66), c[1] * (1 - q * 0.6), c[2] * (1 - q * 0.44)]; };

  /* ── trees ── */
  function tree(B, x, z, h, w, kind, tint, yaw, cast) {
    const u0 = kind / KINDS + 0.002, u1 = (kind + 1) / KINDS - 0.002, v0 = 1 / 3 + 0.002, v1 = 0.999;
    const low = mul(tint, 0.62);
    for (let k = 0; k < 2; k++) {
      const a = yaw + k * Math.PI / 2, dx = Math.cos(a) * w / 2, dz = Math.sin(a) * w / 2;
      B.quad([x - dx, -0.2, z - dz], [x + dx, -0.2, z + dz], [x + dx, h, z + dz], [x - dx, h, z - dz], tint, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]], [low, low, tint, tint]);
    }
    if (cast) {
      const reach = h * 0.6 * slope, cx = x + away[0] * reach, cz = z + away[1] * reach;
      for (let k = 0; k < 7; k++) { const rr = w * (0.17 + R() * 0.17); splat(cx + (R() - 0.5) * w * 0.9, cz + (R() - 0.5) * w * 0.9, rr, rr, 0.5 + R() * 0.45); }
      splat(x + away[0] * reach * 0.5, z + away[1] * reach * 0.5, w * 0.3, w * 0.3, 0.4);
    }
  }
  const kit = { groves, T, N, L, hi, group, mats, tex, chunkAt, wrap, idx, at, headingAt, clear, splat, occupied, shaded, away, PIT, STANDS, mat, trim: Q.trim, banner: k => BANNERS[k] };
  if (V) V.land(kit);                                    // hills, banks and planting
  if (!V) {
    const TINTS = [[1.18, 1.04, 0.78], [1.0, 0.96, 0.84], [1.42, 1.14, 0.66], [0.82, 0.82, 0.76], [1.75, 1.18, 0.55]];  // a few already turning
    const pickTint = () => TINTS[R() < 0.05 ? 4 : (R() * 4) | 0];
    // rows along both barriers: [distance beyond wall, spread, spacing, height, spread, casts shade, open gaps]
    const rows = [[4.5, 3, 7.5, 11, 6, true], [13, 9, 9, 16, 8, true]];
    if (hi) rows.push([28, 16, 11, 18, 9, false], [2.2, 1.4, 6.5, 2.2, 1.8, false]);
    for (const side of [1, -1]) for (const [off, spread, gap, hgt, hv, cast] of rows) {
      for (let s = R() * gap; s < L; s += gap * (0.75 + R() * 0.5)) {
        const q = T.at(s, 0, tmp), wall = (side > 0 ? T.wallR : T.wallL)[q.i], bush = hgt < 5;
        if (occupied(s, side)) continue;
        const d = side * (wall + off + R() * spread), p = at(s, d), h = hgt + R() * hv;
        const w = bush ? h * 1.5 : h * (0.5 + R() * 0.18);
        if (!clear(p[0], p[2], bush ? 1.4 : 3.6) || nearBanking(p[0], p[2])) continue;
        tree(chunkAt(s).trees, p[0], p[2], h, w, bush ? 3 : R() < 0.1 ? 2 : [0, 1, 3][(R() * 3) | 0], mul(pickTint(), 1), R() * 3.14, cast);
      }
    }
    // the park behind: a wall of foliage further back, and single big trees across the infield and beyond
    for (const side of [1, -1]) for (let s = 0; s < L; s += 26) {
      const i = T.at(s, 0, tmp).i, wall = (side > 0 ? T.wallR : T.wallL)[i];
      if (occupied(s, side)) continue;
      const off = side * (wall + (hi ? 52 : 32) + R() * 10), a = at(s - 2, off), b = at(s + 29, off);
      if (!clear(a[0], a[2], 24) || !clear(b[0], b[2], 24) || !clear((a[0] + b[0]) / 2, (a[2] + b[2]) / 2, 24) || nearBanking(a[0], a[2]) || nearBanking(b[0], b[2])) continue;
      const h = 20 + R() * 9, u = R() * 0.5, c = pickTint();
      chunkAt(s).trees.quad([a[0], -1, a[2]], [b[0], -1, b[2]], [b[0], h, b[2]], [a[0], h, a[2]], c, [[u, 0.004], [u + 0.45, 0.004], [u + 0.45, 0.33], [u, 0.33]]);
    }
    const step = hi ? 34 : 52;
    for (let z = z0 - 100; z < z1 + 100; z += step) for (let x = x0 - 100; x < x1 + 100; x += step) {
      const px = x + R() * step, pz = z + R() * step;
      if (!clear(px, pz, hi ? 62 : 44) || nearBanking(px, pz)) continue;
      let best = 1e18, bi = 0; for (let i = 0; i < N; i += 24) { const d = (T.x[i] - px) ** 2 + (T.z[i] - pz) ** 2; if (d < best) { best = d; bi = i; } }
      const h = 18 + R() * 10;
      tree(chunkAt(bi * T.step).trees, px, pz, h, h * 0.85, (R() * 4) | 0, mul(pickTint(), 0.92), R() * 3.14, false);
    }
  }

  /* ── furniture along the lap (before the ground, so their shade is on the grid) ── */
  const vert = (B, a, b, y0, y1, col) => B.quad([a[0], y0, a[2]], [b[0], y0, b[2]], [b[0], y1, b[2]], [a[0], y1, a[2]], col);
  const WHITE = lin("#e9e7df"), RED = lin("#c2161d"), GREEN = lin("#1f7a43"), STEEL = lin("#aeb4b8"), DARK = lin("#26282c"), CONCRETE = lin("#a9a396");
  const RAIL = Q.rail ? Q.rail.map(lin) : [WHITE, RED, WHITE, GREEN];      // barriers, posts and painted run-off of an open circuit
  // a sign panel facing the track on side `side`, reading left to right from there
  function panel(B, s, len, d, y0, y1, side, rect, tint = [1, 1, 1]) {
    const a = at(side > 0 ? s + len : s, d), b = at(side > 0 ? s : s + len, d), [u0, v0, u1, v1] = rect;
    B.quad([a[0], y0, a[2]], [b[0], y0, b[2]], [b[0], y1, b[2]], [a[0], y1, a[2]], tint, [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]);
  }
  // the open valley shows most of the lap at once, so its straights get rows and barrier pieces twice as long
  const straight = i => !(i % 2) && Math.abs(T.curv[i]) < 1 / 500 && Math.abs(T.curv[idx(i + 1)]) < 1 / 500 && Math.abs(T.curv[idx(i + 2)]) < 1 / 500;
  // sharp corners: tyre walls stand on the outside, with the armco moved back behind them
  const bendAt = i => { let k = 0; for (let q = -22; q <= 22; q += 2) { const c = T.curv[idx(i + q)]; if (Math.abs(c) > Math.abs(k)) k = c; } return k; };
  const tyres = [new Uint8Array(N), new Uint8Array(N)];
  for (let i = 0; i < N; i++) { const k = bendAt(i); if (Math.abs(k) > 1 / (V ? 80 : 110)) tyres[k > 0 ? 0 : 1][i] = 1; }
  const RUBBER = lin("#17181a");
  function stack(B, x, z, band) {
    const n = V ? 4 : 6, rad = V ? 0.52 : 0.46, turn = V ? 0.785 : 0, ring = (y, k) => Array.from({ length: n }, (_, j) => { const a = turn + j / n * 6.283; return [x + Math.cos(a) * rad * k, y, z + Math.sin(a) * rad * k]; });
    const lv = [[0, RUBBER], [0.36, band], [0.68, RUBBER], [1.02, null]].map(([y, c]) => ({ r: ring(y, 1), c }));
    for (let l = 0; l < 3; l++) for (let j = 0; j < n; j++) { const a = turn + (j + 0.5) / n * 6.283, q = (j + 1) % n; B.quad(lv[l].r[j], lv[l].r[q], lv[l + 1].r[q], lv[l + 1].r[j], light(lv[l].c, Math.cos(a), 0, Math.sin(a))); }
    const t = lv[3].r, c = light(RUBBER, 0, 1, 0);
    B.quad(t[0], t[1], t[2], t[3], c); if (n === 6) B.quad(t[0], t[3], t[4], t[5], c);
  }
  const quiet = Q.quiet ? Q.quiet(kit) : () => false;     // country road: no hoardings on the straights
  for (const side of [1, -1]) {
    const wallArr = side > 0 ? T.wallR : T.wallL, ty = tyres[side > 0 ? 0 : 1];
    const railD = i => side * (wallArr[idx(i)] + (ty[idx(i)] ? 0.95 : 0));
    const pt = (i, extra = 0, y = 0) => { const k = idx(i), d = railD(k) + side * extra; return [T.x[k] + Math.sin(T.h[k]) * d, y, T.z[k] + Math.cos(T.h[k]) * d]; };
    for (let i = 0, d = 2; i < N; i += d) {
      d = V && straight(i) && straight(idx(i + 2)) && !ty[i] ? 4 : 2;
      const j = Math.min(i + d, N), s = i * T.step, B = chunkAt(s).solid, a = pt(i), b = pt(j), h = T.h[i];
      const n = [-side * Math.sin(h), 0, -side * Math.cos(h)], steel = shaded(light(STEEL, ...n), a[0], a[2]);
      vert(B, a, b, 0.18, 0.46, steel); vert(B, a, b, 0.46, 0.56, mul(steel, 0.35)); vert(B, a, b, 0.56, 0.86, mul(steel, 1.12));
      const corner = Math.abs(bendAt(i)) > 1 / 200;
      vert(B, a, b, 0.9, 1.06, light(corner ? ((i >> 2) % 2 ? RED : WHITE) : V ? RAIL[(i >> 3) % 4] : ((i >> 3) % 2 ? GREEN : WHITE), ...n));   // painted top rail
      const p = pt(i, 0.09);                                                                                             // post
      vert(B, p, [p[0] + Math.cos(h) * 0.14, 0, p[2] - Math.sin(h) * 0.14], 0, 1.12, DARK);
      if (d === 4) { const m = pt(i + 2, 0.09); vert(B, m, [m[0] + Math.cos(h) * 0.14, 0, m[2] - Math.sin(h) * 0.14], 0, 1.12, DARK); }
      if (ty[i]) for (let q = 0; q < 4; q += 2) {
        const c = pt(i + q, -0.95 + 0.47);
        stack(B, c[0], c[2], ((i + q) >> 1) % 6 < 3 ? WHITE : RED);
      }
    }
    // hoardings behind the rail, catch fence in front of the crowds
    for (let s = 4, k = 0; s < L - 9; s += 8.4, k++) {
      const i = (s / T.step) | 0, crowd = occupied(s, side);
      const show = crowd || Math.abs(bendAt(i)) > 1 / 300 || ((s / (V ? 100 : 170) + (side > 0 ? 0.5 : 0)) | 0) % (V ? 2 : 3) === 0 && !quiet(s);
      if (show && !(Math.abs(s - BRIDGE) < 14)) {
        const d = side * (Math.max(wallArr[i], wallArr[idx(i + 4)]) + (ty[i] ? 1.3 : 0.4));
        panel(chunkAt(s).signs, s, 8, d, 0.98, 2.0, side, BANNERS[(((s / 67) | 0) * 3 + (side > 0 ? 5 : 0)) % BANNERS.length]);
      }
      if (crowd) {
        const B = chunkAt(s).solid, d = side * (wallArr[i] + 1.9), a = at(s, d), b = at(s + 8.4, d);
        vert(B, a, [a[0] + 0.14, 0, a[2]], 0, 4.2, DARK);
        for (const y of [2.5, 3.25, 4.1]) vert(B, a, b, y, y + 0.045, lin("#6d7277"));
      }
    }
    // tall slim posts every 40 m (30 in the open valley): something to feel the speed against
    for (let s = 20, gap = V ? 30 : 40; s < L; s += gap) {
      const i = (s / T.step) | 0, p = pt(i, 0.5);
      if (occupied(s, side)) continue;
      const B = chunkAt(s).solid; B.box(p[0], 1.0, p[2], 0.14, 2.0, 0.14, T.h[i], WHITE); B.box(p[0], 2.14, p[2], 0.18, 0.3, 0.18, T.h[i], (s / gap | 0) % 2 ? RED : V ? RAIL[3] : lin("#f4a014"));
    }
  }
  // marshal posts
  for (let s = 260, k = 0; s < L - 100; s += 345, k++) {
    let side = k % 2 ? 1 : -1; if (occupied(s, side)) side = -side;
    const i = (s / T.step) | 0, d = side * ((side > 0 ? T.wallR : T.wallL)[i] + 2.6), p = at(s, d), h = T.h[i];
    if (occupied(s, side) || !clear(p[0], p[2], 1.4)) continue;
    const c = chunkAt(s);
    c.solid.box(p[0], 0.6, p[2], 2.2, 1.2, 1.8, h, WHITE); for (const q of [-1, 1]) c.solid.box(p[0] + Math.cos(h) * q, 1.9, p[2] - Math.sin(h) * q, 0.1, 1.5, 0.1, h, DARK);
    c.solid.box(p[0], 2.75, p[2], 2.6, 0.2, 2.2, h, lin("#f07d12"), true);
    panel(c.signs, s - 0.7, 1.4, d - side * 0.95, 0.1, 1.5, side, MARSHAL);
  }
  // brake boards: 150 / 100 / 50 before the big stops, on the outside of the corner
  for (const c of T.corners.filter(c => c.board)) {
    const k = T.curv[idx(Math.round((c.from + 22) / T.step))], side = k > 0 ? 1 : -1;
    [150, 100, 50].forEach((m, n) => {
      const s = wrap(c.from - m), i = (s / T.step) | 0, edge = (side > 0 ? T.wR[i] + T.kerbR[i] : T.wL[i] + T.kerbL[i]);
      const d = side * (edge + 2.4), p = at(s, d), h = T.h[i], B = chunkAt(s).signs, rx = Math.sin(h) * 0.85, rz = Math.cos(h) * 0.85, [u0, v0, u1, v1] = BOARDS[n];
      // faces the oncoming cars
      B.quad([p[0] - rx, 0.55, p[2] - rz], [p[0] + rx, 0.55, p[2] + rz], [p[0] + rx, 2.25, p[2] + rz], [p[0] - rx, 2.25, p[2] - rz], [1, 1, 1], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]);
      chunkAt(s).solid.box(p[0] + Math.cos(h) * 0.08, 0.35, p[2] - Math.sin(h) * 0.08, 0.1, 0.7, 0.5, h, DARK);
    });
  }

  /* ── grandstands ── */
  for (const [a, b, side, main] of STANDS) {
    const segs = Math.max(1, Math.round((b - a) / 14)), len = (b - a) / segs;
    let base = 0; for (let s = a; s <= b; s += 4) base = Math.max(base, (side > 0 ? T.wallR : T.wallL)[idx(Math.round(wrap(s) / T.step))]);
    const kind = main || (V && !Q.openStands ? null : "open");
    if (kind) buildStand({ a, b, side, base, hi, world: at, chunkAt, shirts: Q.shirts, seed: Q.seed + a, kind, paint: Q.trim && lin(Q.trim[2]) });   // a model in place of the plain blocks below
    for (let k = 0; k < segs; k++) {
      const s = a + k * len, c = chunkAt(s + len / 2), h = headingAt(s + len / 2), n = [-side * Math.sin(h), 0, -side * Math.cos(h)];
      const P = (u, off, y) => at(s + u * len, side * (base + off), y);
      if (!clear(P(0.5, 14, 0)[0], P(0.5, 14, 0)[2], 4)) continue;
      if (V && [0, 0.5, 1].some(u => [3.4, 13.4].some(o => !clear(P(u, o, 0)[0], P(u, o, 0)[2], 2)))) continue;
      const shadow = () => { const p = P(0.5, 8, 0); splat(p[0] + away[0] * 6, p[2] + away[1] * 6, 8, 8, 0.5); };
      if (kind) { shadow(); continue; }
      const wall = light(CONCRETE, ...n);
      c.solid.quad(P(0, 3.4, 0), P(1, 3.4, 0), P(1, 3.4, 1.7), P(0, 3.4, 1.7), wall);
      c.solid.quad(P(0, 3.35, 1.45), P(1, 3.35, 1.45), P(1, 3.35, 1.75), P(0, 3.35, 1.75), light(V ? [WHITE, RED, WHITE, GREEN][k % 4] : k % 2 ? RED : GREEN, ...n));
      const [u0, v0, u1, v1] = CROWD, U = (u0 + (k % 3) * 0.31 * (u1 - u0)), W = (u1 - u0) * 0.36;
      const order = side > 0 ? [1, 0] : [0, 1];
      c.signs.quad(P(order[0], 3.5, 1.7), P(order[1], 3.5, 1.7), P(order[1], 13, 8.4), P(order[0], 13, 8.4), [1.05, 1.0, 0.95], [[U, v0], [U + W, v0], [U + W, v1], [U, v1]]);
      c.solid.quad(P(0, 13, 0), P(1, 13, 0), P(1, 13, 11.6), P(0, 13, 11.6), mul(CONCRETE, 0.55));
      if (V) c.solid.quad(P(0, 13.05, 8.6), P(1, 13.05, 8.6), P(1, 13.05, 10.4), P(0, 13.05, 10.4), [WHITE, RED, WHITE, GREEN][k % 4]);   // painted across the back
      c.solid.quad(P(0, 5.2, 11.0), P(1, 5.2, 11.0), P(1, 13.4, 12.0), P(0, 13.4, 12.0), light(lin(V ? "#f3f3ee" : "#cfd3d6"), ...n));      // roof
      c.solid.quad(P(0, 5.2, 10.55), P(1, 5.2, 10.55), P(1, 5.2, 11.0), P(0, 5.2, 11.0), light(k % 2 ? RED : WHITE, ...n));
      for (const u of [0, 1]) {
        if (u && k < segs - 1) continue;
        c.solid.quad(P(u, 3.4, 0), P(u, 13, 0), P(u, 13, 8.6), P(u, 3.4, 1.7), mul(CONCRETE, 0.8));
        const p = P(u, 12.6, 0); c.solid.box(p[0], 5.8, p[2], 0.3, 11.6, 0.3, h, DARK);
      }
      shadow();
    }
  }

  /* ── pit building, pit lane, tower ── */
  if (V) V.pit(kit, { FACADE, CROWD, TITLE });
  else {
    let base = 0; for (let s = PIT[0]; s <= PIT[1]; s += 4) base = Math.max(base, T.wallR[idx(Math.round(wrap(s) / T.step))]);
    for (let s = PIT[0], k = 0; s < PIT[1] - 1; s += 21.5, k++) {
      const e = s + 21.5, c = chunkAt(s + 10), h = headingAt(s + 10), n = [-Math.sin(h), 0, -Math.cos(h)];
      const P = (u, off, y) => at(u, base + off, y), [u0, v0, u1, v1] = FACADE;
      c.solid.quad(P(s, 0.8, 0.02), P(e, 0.8, 0.02), P(e, 9, 0.02), P(s, 9, 0.02), lin("#57585c"));                    // pit lane
      c.solid.quad(P(s, 3.4, 0.03), P(e, 3.4, 0.03), P(e, 3.6, 0.03), P(s, 3.6, 0.03), lin("#dad8d0"));
      c.signs.quad(P(e, 9, 0), P(s, 9, 0), P(s, 9, 7.2), P(e, 9, 7.2), [1, 1, 1], [[u0, v0], [u0 + (u1 - u0) * 0.5, v0], [u0 + (u1 - u0) * 0.5, v1], [u0, v1]]);
      c.solid.quad(P(s, 7.8, 7.2), P(e, 7.8, 7.2), P(e, 7.8, 8.0), P(s, 7.8, 8.0), light(WHITE, ...n));                // terrace
      c.solid.quad(P(s, 7.8, 8.0), P(e, 7.8, 8.0), P(e, 20, 8.6), P(s, 20, 8.6), light(CONCRETE, 0, 1, 0));
      const [a0, b0, a1, b1] = CROWD;
      c.signs.quad(P(e, 10, 8.0), P(s, 10, 8.0), P(s, 11.5, 9.4), P(e, 11.5, 9.4), [1, 1, 1], [[a0, b0], [a0 + (a1 - a0) * 0.6, b0], [a0 + (a1 - a0) * 0.6, b0 + (b1 - b0) * 0.3], [a0, b0 + (b1 - b0) * 0.3]]);
      c.solid.quad(P(s, 20, 0), P(e, 20, 0), P(e, 20, 8.6), P(s, 20, 8.6), mul(CONCRETE, 0.7));
      for (const u of [s, e]) c.solid.quad(P(u, 9, 0), P(u, 20, 0), P(u, 20, 8.4), P(u, 9, 7.2), mul(CONCRETE, 0.85));
      const p = P(s + 10, 14, 0); splat(p[0] + away[0] * 8, p[2] + away[1] * 8, 12, 12, 0.6);
    }
    const s = PIT[1] + 8, c = chunkAt(s), p = at(s, base + 14), h = headingAt(s);
    c.solid.box(p[0], 9, p[2], 6, 18, 6, h, CONCRETE); c.solid.box(p[0], 19.6, p[2], 9, 3.2, 9, h, lin("#35506b"), true); c.solid.box(p[0], 21.5, p[2], 9.6, 0.6, 9.6, h, WHITE, true);
    panel(c.signs, s - 3, 6, base + 10.9, 12, 14.5, 1, TITLE);
  }

  /* ── the old banking's bridge, or the valley's footbridge ── */
  if (V) V.footbridge(kit, { TITLE, BANNERS });
  else {
    const c = chunkAt(BRIDGE), B = c.solid, { x, z, h, fx, fz, rx, rz } = bridge, i = (BRIDGE / T.step) | 0;
    const P = (along, across, y) => [x + fx * along + rx * across, y, z + fz * along + rz * across];
    const half = [T.wallR[i] + 3.2, T.wallL[i] + 3.2], old = lin("#9b9384"), moss = lin("#77785f"), R2 = rng(33);
    const stain = () => { const k = R2(); return mul(k < 0.25 ? moss : old, 0.85 + R2() * 0.3); };
    for (const side of [1, -1]) {
      const w = half[side > 0 ? 0 : 1];
      for (const q of [-1, 1]) { const p = P(q * 3.8, side * w, 0); B.box(p[0], 3.3, p[2], 1.6, 6.6, 2.2, h, old); }
      // the banked road runs on into the woods, sinking to the ground, its outer edge lifted
      for (let k = 0; k < 9; k++) {
        const u = a => side * (w + a * 13), y = a => Math.max(0.3, 6.5 - Math.pow(a / 9, 1.5) * 6.4), bend = a => a * a * 0.35, tilt = a => 3.2 * Math.min(1, a / 2);
        const A = [P(-6 + bend(k), u(k), y(k)), P(-6 + bend(k + 1), u(k + 1), y(k + 1))], Z = [P(6 + bend(k), u(k), y(k) + tilt(k)), P(6 + bend(k + 1), u(k + 1), y(k + 1) + tilt(k + 1))];
        B.quad(A[0], A[1], Z[1], Z[0], light(stain(), 0, 1, 0));
        for (const E of [A, Z]) B.quad([E[0][0], E[0][1] - 1.1, E[0][2]], [E[1][0], E[1][1] - 1.1, E[1][2]], [E[1][0], E[1][1] + 0.5, E[1][2]], [E[0][0], E[0][1] + 0.5, E[0][2]], mul(stain(), 0.85));
        if (k % 2) { const p = P(bend(k), u(k), 0); B.box(p[0], (y(k) - 0.4) / 2, p[2], 1.2, Math.max(0.1, y(k) - 0.4), 7, h, mul(old, 0.8)); }
      }
    }
    // deck over the track: clear height 6.3 m, weathered slabs
    const [wr, wl] = half, W = wr + wl;
    for (let k = 0; k < 10; k++) {
      const a = -wl + W * k / 10, b = -wl + W * (k + 1) / 10;
      for (const q of [-6, 6]) {
        B.quad(P(q, a, 6.3), P(q, b, 6.3), P(q, b, 7.5), P(q, a, 7.5), mul(stain(), 0.95));
        B.quad(P(q, a, 7.5), P(q, b, 7.5), P(q, b, 8.4), P(q, a, 8.4), mul(stain(), 1.1));
      }
      B.quad(P(-6, a, 6.3), P(6, a, 6.3), P(6, b, 6.3), P(-6, b, 6.3), mul(old, 0.34 + (k % 2) * 0.08));
      B.quad(P(-6, a, 7.5), P(6, a, 7.5), P(6, b, 7.5), P(-6, b, 7.5), light(stain(), 0, 1, 0));
    }
    panel(c.signs, BRIDGE - 6.05, 0.01, 0, 0, 0, 1, TITLE);   // (keeps the chunk's sign mesh non-empty)
    const q = P(-6.06, -4.5, 0), r = P(-6.06, 4.5, 0), [u0, v0, u1, v1] = TITLE;
    c.signs.quad([q[0], 6.45, q[2]], [r[0], 6.45, r[2]], [r[0], 8.3, r[2]], [q[0], 8.3, q[2]], [0.85, 0.85, 0.85], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]);
    for (let d = -T.wallL[i]; d <= T.wallR[i]; d += 3) splat(x + rx * d + away[0] * 9, z + rz * d + away[1] * 9, 7, 7, 0.9);
  }

  /* ── start line, grid and gantry ── */
  {
    const c = chunkAt(0), B = chunkAt(-20).solid;
    // chequered line
    for (let k = 0; k < 16; k++) for (let j = 0; j < 2; j++) {
      const w = T.wL[0] + T.wR[0], a = -T.wL[0] + w * k / 16, b = -T.wL[0] + w * (k + 1) / 16;
      c.solid.quad(at(j * 0.7, a, 0.012), at((j + 1) * 0.7, a, 0.012), at((j + 1) * 0.7, b, 0.012), at(j * 0.7, b, 0.012), lin((k + j) % 2 ? "#141414" : "#e8e6de"));
    }
    // grid boxes: two by two, staggered, 8 m apart (the car's nose sits under the front bar)
    for (let k = 0; k < 8; k++) {
      const s = -(8 + k * 8), d = k % 2 ? 2.7 : -2.7, nose = s + 2.55, white = lin("#e8e6de");
      const bar = (s0, s1, d0, d1) => B.quad(at(s0, d0, 0.012), at(s1, d0, 0.012), at(s1, d1, 0.012), at(s0, d1, 0.012), white);
      bar(nose, nose + 0.18, d - 1.3, d + 1.3); bar(nose - 1.6, nose, d - 1.3, d - 1.16); bar(nose - 1.6, nose, d + 1.16, d + 1.3);
    }
    const h = headingAt(9), post = [-(T.wallL[4] + 1.0), T.wallR[4] + 1.0];
    for (const d of post) { const p = at(9, d); c.solid.box(p[0], 4.1, p[2], 0.6, 8.2, 0.6, h, DARK); }
    const mid = at(9, (post[0] + post[1]) / 2);
    c.solid.box(mid[0], 7.75, mid[2], 0.8, 0.9, post[1] - post[0], h, lin("#3a3d44"), true);
    c.solid.box(mid[0], 6.55, mid[2], 0.1, 0.12, post[1] - post[0], h, STEEL, true);
    const w = at(8.55, -6), e = at(8.55, 6), [u0, v0, u1, v1] = TITLE;
    c.signs.quad([w[0], 8.25, w[2]], [e[0], 8.25, e[2]], [e[0], 10.3, e[2]], [w[0], 10.3, w[2]], [1, 1, 1], [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]);
    for (let k = 0; k < 5; k++) { const p = at(8.8, (k - 2) * 1.5); c.solid.box(p[0], 6.6, p[2], 0.3, 1.25, 1.15, h, lin("#0e0f12"), true); }
  }
  // the five red lights, facing the grid
  const lamps = new Build(), off = lin("#2a0c0c"), lit = [3.2, 0.12, 0.06], per = [];
  for (let k = 0; k < 5; k++) {
    const d0 = lamps.n;
    for (const y of [6.3, 6.9]) {
      const d = (k - 2) * 1.5, ring = Array.from({ length: 10 }, (_, j) => { const a = j / 10 * 6.283; return at(8.6, d + Math.cos(a) * 0.25, y + Math.sin(a) * 0.25); });
      const centre = at(8.57, d, y), c0 = lamps.v(...centre, off), r0 = ring.map(p => lamps.v(...p, off));
      for (let j = 0; j < 10; j++) lamps.i.push(c0, r0[(j + 1) % 10], r0[j]);
    }
    per.push([d0, lamps.n]);
  }
  const lampMesh = lamps.mesh(mat({ fog: false, side: THREE.DoubleSide }), "startLights");
  group.add(lampMesh);
  let shown = 0;
  function setLights(n) {
    if (n === shown) return; shown = n;
    const a = lampMesh.geometry.attributes.color;
    per.forEach(([s, e], k) => { const c = k < n ? lit : off; for (let i = s; i < e; i++) a.setXYZ(i, c[0], c[1], c[2]); });
    a.needsUpdate = true;
  }

  /* ── ground ribbon: one strip across, wall to wall, nothing overlapping ── */
  const COL = {}; for (const k in Q.colours) COL[k] = lin(Q.colours[k]);
  const K = 1 / 0.76;                                       // makes up for the grain texture's mean
  const ROAD = 9, rowStep = hi ? 1 : 2;
  const noise = (x, z) => 0.5 + 0.25 * Math.sin(x * 0.13 + Math.sin(z * 0.07) * 3) + 0.25 * Math.sin(z * 0.19 - x * 0.05);
  // rubber laid on the racing line: two wheel tracks in a broader darkening, heavier into the stops
  const braking = T.corners.filter(c => c.board || Q.marks.includes(c.name)).map(c => [c.from - 110, c.from + 30]);
  for (let i0 = 0, rows = 1; i0 < N; i0 += rows) {
    rows = !V || !straight(i0) ? rowStep : hi && !Q.longRows ? 2 : straight(idx(i0 + 2)) && !T.kerbR[i0] && !T.kerbL[i0] ? 4 : 2;
    const i1 = Math.min(i0 + rows, N), s = i0 * T.step, C = chunkAt(s + T.step), B = C.ribbon;
    const vtx = (i, d, col, y = 0) => {
      const k = idx(i), x = T.x[k] + Math.sin(T.h[k]) * d, z = T.z[k] + Math.cos(T.h[k]) * d;
      return B.v(x, y, z, shaded(col, x, z), x / 6, z / 6);
    };
    // a band from lateral d0(i) to d1(i), flat colour along this row
    const band = (a0, a1, b0, b1, ca, cb, y = 0) => {
      if (Math.abs(a1 - a0) < 0.02 && Math.abs(b1 - b0) < 0.02) return;
      const k = vtx(i0, a0, ca, y); vtx(i0, a1, cb, y); vtx(i1, b1, cb, y); vtx(i1, b0, ca, y);
      B.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
    };
    const j = idx(i1), heavy = braking.some(([a, b]) => s > a && s < b) ? 0.34 : 0.2;
    const roadCol = (i, d) => {
      const q = d - T.line[idx(i)], rub = heavy * Math.exp(-q * q / 3.2) + 0.1 * Math.exp(-((Math.abs(q) - 0.85) ** 2) / 0.12);
      return mul(COL.road, K * (1 - rub) * (0.93 + 0.14 * noise(i * 0.9, d * 4)));
    };
    const L0 = -T.wL[i0], R0 = T.wR[i0], L1 = -T.wL[j], R1 = T.wR[j], W = 0.28, white = mul(COL.line, K);
    const lane = (l, r, n) => l + W + (r - l - 2 * W) * n / ROAD;
    for (let n = 0; n < ROAD; n++) {
      const a0 = lane(L0, R0, n), a1 = lane(L0, R0, n + 1), b0 = lane(L1, R1, n), b1 = lane(L1, R1, n + 1);
      const k = vtx(i0, a0, roadCol(i0, a0)); vtx(i0, a1, roadCol(i0, a1)); vtx(i1, b1, roadCol(j, b1)); vtx(i1, b0, roadCol(j, b0));
      B.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
    }
    band(L0, L0 + W, L1, L1 + W, white, white); band(R0 - W, R0, R1 - W, R1, white, white);
    for (const side of [1, -1]) {
      const wArr = side > 0 ? T.wR : T.wL, kArr = side > 0 ? T.kerbR : T.kerbL, rArr = side > 0 ? T.runR : T.runL, wall = side > 0 ? T.wallR : T.wallL, ty = tyres[side > 0 ? 0 : 1];
      // distances from the centre line at both rows
      let a = wArr[i0], b = wArr[j];
      const strip = (na, nb, col, y = 0, col2 = col) => { if (side > 0) band(a, na, b, nb, col, col2, y); else band(-na, -a, -nb, -b, col2, col, y); a = na; b = nb; };
      const end = i => wall[i] + (ty[i] ? 0.95 : 0) + 0.02, kerbA = kArr[i0], kerbB = kArr[j], run = rArr[i0];
      const lim = (v, i) => Math.min(v, end(i));
      if (kerbA || kerbB) {
        const red = (i0 >> 1) % 2 ? COL.red : COL.white;
        strip(lim(a + kerbA, i0), lim(b + kerbB, j), mul(red, K), 0.018);
        strip(lim(a + (kerbA ? 0.9 : 0), i0), lim(b + (kerbB ? 0.9 : 0), j), mul(COL.green, K), 0.008);
      }
      const bands = ((s / 14) | 0) % 2; let patchy = 0.82 + 0.36 * noise(T.x[i0] * 1.7 + side * 40, T.z[i0] * 1.7); if (V) patchy = 1 + (patchy - 1) * (Q.mown || 0.3);   // parched turf is not mown in stripes
      const grass = mul(bands ? COL.grass : COL.grass2, K * patchy), grass2 = mul(bands ? COL.grass2 : COL.grass, K * (1.64 - patchy));
      if (run === 2) {
        strip(a + (end(i0) - a) * 0.72, b + (end(j) - b) * 0.72, mul(COL.runoff, K * (0.9 + 0.2 * patchy)));
        const stripe = V ? ((i0 >> 3) % 2 ? RAIL[3] : WHITE) : ((i0 >> 2) % 3 === 0 ? RED : (i0 >> 2) % 3 === 1 ? WHITE : GREEN);
        strip(lim(a + 1.4, i0), lim(b + 1.4, j), mul(stripe, K * 0.9));
        strip(end(i0), end(j), mul(COL.runoff, K * 0.8));
      } else if (run === 1) {
        strip(lim(a + 1.5, i0), lim(b + 1.5, j), grass);
        strip(a + (end(i0) - a) * 0.5, b + (end(j) - b) * 0.5, mul(COL.gravel, K * (0.9 + 0.2 * patchy)));
        strip(end(i0), end(j), mul(COL.gravel, K * (1.1 - 0.2 * patchy)));
      } else {
        for (const [f, c] of V ? [[0.2, grass], [0.5, grass2], [1, grass]] : [[0.2, grass], [0.3, grass2], [0.45, grass], [0.62, grass2], [0.8, grass], [1, grass2]]) strip(a + (end(i0) - a) * f, b + (end(j) - b) * f, mul(c, V ? 1 : 0.93 + 0.14 * R()));
      }
      // darker forest floor behind the barrier (the valley has none: its ground runs on as it is)
      if (V && !(Q.wood && Q.wood(s, side) > 0.5)) continue;
      const F = C.floor, fv = (i, d) => { const k = idx(i), x = T.x[k] + Math.sin(T.h[k]) * d * side, z = T.z[k] + Math.cos(T.h[k]) * d * side; return F.v(x, 0, z, shaded(mul(COL.forest, K), x, z), x / 9, z / 9); };
      const q = F.n; fv(i0, end(i0)); fv(i1, end(j)); fv(i1, end(j) + 14); fv(i0, end(i0) + 14);
      if (side > 0) F.i.push(q, q + 2, q + 1, q, q + 3, q + 2); else F.i.push(q, q + 1, q + 2, q, q + 2, q + 3);
    }
  }

  /* ── assemble ── */
  const orders = { ribbon: 0, solid: 0, signs: 0, trees: 1, floor: -4 };
  const parts = chunks.map(c => {
    const g = new THREE.Group();
    for (const k in c) { const m = c[k].mesh(mats[k], k, orders[k]); if (m) g.add(m); }
    const box = new THREE.Box3(); g.children.forEach(m => { m.geometry.computeBoundingBox(); box.union(m.geometry.boundingBox); });
    group.add(g);
    return { g, sphere: box.getBoundingSphere(new THREE.Sphere()) };
  });

  // endless park floor: drawn first without writing depth, so nothing can ever fight with it
  {
    const size = Q.ground || 6000, geo = new THREE.PlaneGeometry(size, size);
    geo.rotateX(-Math.PI / 2);
    const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * size / 56, uv.getY(i) * size / 56);
    const ground = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex.turf, color: new THREE.Color(...Q.tint), depthWrite: false, toneMapped: false }));
    ground.position.set((x0 + x1) / 2, 0, (z0 + z1) / 2); ground.renderOrder = -5; ground.name = "ground";
    group.add(ground);
  }
  const sky = Q.dome(); group.add(sky);
  const fog = new THREE.Fog(new THREE.Color(DAY.haze), ...Q.fog(hi));

  // lights are for the cars only; everything here has its light baked in
  const sun = new THREE.DirectionalLight(new THREE.Color(Q.lamp[0]), Q.lamp[1]);
  sun.position.set(SUN[0] * 100, SUN[1] * 100, SUN[2] * 100);
  group.add(sun, new THREE.HemisphereLight(new THREE.Color(Q.fill[0]), new THREE.Color(Q.fill[1]), Q.fill[2]));

  function update(camera) {
    sky.position.copy(camera.position);
    const far = Q.view(hi);
    for (let k = 0; k < parts.length; k++) { const p = parts[k]; p.g.visible = camera.position.distanceTo(p.sphere.center) - p.sphere.radius < far; }
  }

  return { group, update, sun, setLights, sky, fog };
}
