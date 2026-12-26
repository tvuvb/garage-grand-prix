// Track geometry. Pure maths, no three.js, so it also runs in Node tests.
// World axes: x east, z south (z = -y of the data), y up. Heading h: forward = (cos h, -sin h) in (x, z), the same as
// three.js rotation.y = h for a model that faces +x. Right of forward = (sin h, cos h). Lateral offset d is + to the right.
export const TAU = Math.PI * 2;
export const wrapAngle = a => { a = (a + Math.PI) % TAU; return (a < 0 ? a + TAU : a) - Math.PI; };

const catmull = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);

// closed polyline -> n points evenly spaced along its length
function resample(cols, step) {
  const n = cols[0].length, X = cols[0], Z = cols[1], SUB = 8, fine = cols.map(() => []), len = [0];
  for (let i = 0; i < n; i++) for (let k = 0; k < SUB; k++) {
    const t = k / SUB; cols.forEach((c, j) => fine[j].push(catmull(c[(i + n - 1) % n], c[i], c[(i + 1) % n], c[(i + 2) % n], t)));
  }
  const m = fine[0].length;
  for (let i = 0; i < m; i++) len.push(len[i] + Math.hypot(fine[0][(i + 1) % m] - fine[0][i], fine[1][(i + 1) % m] - fine[1][i]));
  const total = len[m], count = Math.round(total / step), out = cols.map(() => new Float64Array(count));
  for (let i = 0, j = 0; i < count; i++) {
    const s = (i / count) * total; while (len[j + 1] < s) j++;
    const t = (s - len[j]) / (len[j + 1] - len[j]);
    out.forEach((o, k) => { o[i] = fine[k][j] + (fine[k][(j + 1) % m] - fine[k][j]) * t; });
  }
  return { cols: out, total, count };
}
// closed moving average, weight falls off linearly
function blur(a, r) {
  const n = a.length, o = new Float64Array(n); let w = 0; for (let k = -r; k <= r; k++) w += r + 1 - Math.abs(k);
  for (let i = 0; i < n; i++) { let v = 0; for (let k = -r; k <= r; k++) v += a[(i + k + n) % n] * (r + 1 - Math.abs(k)); o[i] = v / w; }
  return o;
}

export function createTrack(data, opt = {}) {
  const step = opt.step || 2, startShift = data.startShift || 0, widen = opt.widen || 1.2;   // widen: arcade racing needs a bit more room than the real road
  let src = data.centre;
  const R = resample([src.map(p => p[0]), src.map(p => -p[1]), src.map(p => p[2]), src.map(p => p[3])], step);
  let [x, z, wR, wL] = R.cols; const n = R.count;
  const roll = a => { const k = ((Math.round(startShift / step) % n) + n) % n, o = new Float64Array(n); for (let i = 0; i < n; i++) o[i] = a[(i + k) % n]; return o; };
  x = roll(blur(x, 3)); z = roll(blur(z, 3)); wR = roll(blur(wR, 6)).map(v => v * widen); wL = roll(blur(wL, 6)).map(v => v * widen);
  const s = new Float64Array(n + 1), h = new Float64Array(n), k = new Float64Array(n);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; s[i + 1] = s[i] + Math.hypot(x[j] - x[i], z[j] - z[i]); }
  const length = s[n];
  for (let i = 0; i < n; i++) { const a = (i + n - 1) % n, b = (i + 1) % n; h[i] = Math.atan2(-(z[b] - z[a]), x[b] - x[a]); }
  for (let i = 0; i < n; i++) { const a = (i + n - 1) % n, b = (i + 1) % n; k[i] = wrapAngle(h[b] - h[a]) / (2 * length / n); }
  const curv = blur(k, 2);                                   // + turns left, - turns right (1/m)

  const T = { id: data.id, name: data.name, theme: data.theme || "park", buildings: data.buildings || null, flying: data.flying || { back: 160, speed: 30 }, n, step: length / n, length, x, z, h, curv, wR, wL, s: s.subarray(0, n), line: new Float64Array(n), lineCurv: new Float64Array(n) };

  // nearest point on the centre line. hint = last known index (fast local search); omit it for a full search.
  T.locate = (px, pz, hint, out = {}) => {
    let best = 0, bd = Infinity;
    if (hint == null) { for (let i = 0; i < n; i++) { const d = (x[i] - px) ** 2 + (z[i] - pz) ** 2; if (d < bd) { bd = d; best = i; } } }
    else { for (let q = -24; q <= 24; q++) { const i = ((hint + q) % n + n) % n, d = (x[i] - px) ** 2 + (z[i] - pz) ** 2; if (d < bd) { bd = d; best = i; } }
      if (bd > 80 * 80) return T.locate(px, pz, null, out); }
    const c = Math.cos(h[best]), sn = Math.sin(h[best]), dx = px - x[best], dz = pz - z[best];
    const along = dx * c - dz * sn;
    out.i = best; out.d = dx * sn + dz * c; out.s = ((s[best] + along) % length + length) % length;
    out.h = h[best] + curv[best] * along; out.curv = curv[best]; out.wR = wR[best]; out.wL = wL[best];
    return out;
  };
  // position at distance s0 along the lap and offset d to the right
  T.at = (s0, d = 0, out = {}) => {
    s0 = ((s0 % length) + length) % length;
    const f = s0 / length * n, i = Math.floor(f) % n, j = (i + 1) % n, t = f - Math.floor(f);
    const hh = h[i] + wrapAngle(h[j] - h[i]) * t;
    out.x = x[i] + (x[j] - x[i]) * t + Math.sin(hh) * d; out.z = z[i] + (z[j] - z[i]) * t + Math.cos(hh) * d;
    out.h = hh; out.i = i; out.curv = curv[i] + (curv[j] - curv[i]) * t; out.wR = wR[i]; out.wL = wL[i];
    return out;
  };
  // racing line as an offset from the centre line, plus its own curvature
  if (data.line) {
    const L = resample([data.line.map(p => p[0]), data.line.map(p => -p[1])], step), lx = L.cols[0], lz = L.cols[1];
    const off = new Float64Array(n); let j = 0, bd = Infinity;
    for (let q = 0; q < L.count; q++) { const d = (lx[q] - x[0]) ** 2 + (lz[q] - z[0]) ** 2; if (d < bd) { bd = d; j = q; } }
    for (let i = 0; i < n; i++) {
      let b = Infinity, at = j; const c = Math.cos(h[i]), sn = Math.sin(h[i]);
      for (let q = -10; q <= 14; q++) { const m = (j + q + L.count) % L.count, along = Math.abs((lx[m] - x[i]) * c - (lz[m] - z[i]) * sn); if (along < b && Math.hypot(lx[m] - x[i], lz[m] - z[i]) < 14) { b = along; at = m; } }
      j = at; off[i] = (lx[j] - x[i]) * sn + (lz[j] - z[i]) * c;
    }
    T.line = blur(off, 4);
    const X = i => x[i] + Math.sin(h[i]) * T.line[i], Z = i => z[i] + Math.cos(h[i]) * T.line[i], q = 3;
    const kk = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = (i + n - q) % n, b = (i + q) % n, ax = X(a), az = Z(a), bx = X(i), bz = Z(i), cx = X(b), cz = Z(b);
      const cr = (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
      kk[i] = -2 * cr / (Math.hypot(bx - ax, bz - az) * Math.hypot(cx - bx, cz - bz) * Math.hypot(cx - ax, cz - az) || 1);
    }
    T.lineCurv = blur(kk, 3);
  }
  // named corners, in lap distance from the start line
  const sh = v => ((v - startShift) % length + length) % length;
  T.corners = (data.corners || []).map(c => ({ name: c.name, dir: c.dir, board: !!c.board, from: sh(c.from), apex: sh(c.apex), to: sh(c.to) }));

  // Edges shared by the driving and the scenery, per sample, as distances from the centre line (always positive):
  // kerbR/kerbL = kerb width (0 = none), wallR/wallL = barrier, runR/runL = what lies beyond the kerb: 0 grass, 1 gravel, 2 asphalt.
  T.kerbR = new Float64Array(n); T.kerbL = new Float64Array(n); T.runR = new Uint8Array(n); T.runL = new Uint8Array(n);
  const wide = [new Float64Array(n).fill(9), new Float64Array(n).fill(9)];          // [right, left] room between road edge and wall
  const near = (i, r, f) => { for (let q = -r; q <= r; q++) f((i + q + n) % n, q); };
  const bend = blur(curv, 5), B = 1 / 240;
  for (let i = 0; i < n; i++) if (Math.abs(bend[i]) > B) {
    const right = bend[i] < 0, sharp = Math.abs(bend[i]) > 1 / 130;
    near(i, 6, j => { (right ? T.kerbR : T.kerbL)[j] = 1.3; });                      // inside kerb
    near(i, 10, j => { (right ? T.kerbL : T.kerbR)[j] = 1.1; });                     // exit kerb on the outside
    if (sharp) near(i, 34, (j, q) => { const o = right ? 1 : 0; wide[o][j] = Math.max(wide[o][j], 26 - Math.abs(q) * 0.45); });
  }
  for (const c of data.corners || []) for (let v = sh(c.from) - 40, e = v + ((c.to - c.from + length) % length) + 110; v < e; v += length / n) {
    const i = Math.floor(((v % length + length) % length) / length * n) % n, o = c.run === "asphalt" ? 2 : c.run === "gravel" ? 1 : 0;
    if (c.dir === "right" || c.dir === "both") T.runL[i] = o; if (c.dir === "left" || c.dir === "both") T.runR[i] = o;
  }
  const wall = (w, room, side) => {                                                 // side +1 right, -1 left
    const o = new Float64Array(n);
    for (let i = 0; i < n; i++) { o[i] = w[i] + room[i]; near(i, 7, j => { const kk = curv[j] * -side; if (kk > 0) o[i] = Math.min(o[i], Math.max(w[i] + 1.6, 0.72 / kk)); }); }
    return blur(o, 5);
  };
  T.wallR = wall(wR, wide[0], 1); T.wallL = wall(wL, wide[1], -1);
  // surface under a point: "road" | "kerb" | "asphalt" | "grass" | "gravel"
  T.surface = (i, d) => {
    const r = d >= 0, a = Math.abs(d), w = r ? wR[i] : wL[i], kb = r ? T.kerbR[i] : T.kerbL[i];
    if (a <= w) return "road"; if (a <= w + kb) return "kerb";
    const g = r ? T.runR[i] : T.runL[i]; return g === 2 ? "asphalt" : g === 1 && a > w + kb + 1.5 ? "gravel" : "grass";
  };
  return T;
}
