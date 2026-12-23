// Shared by the scenery themes: random numbers, colours, the baked daylight, the geometry builder and canvas textures.
const THREE = window.THREE;

// the daylight of the circuit being built (set by setDay before anything is made)
export const DAY = { sun: [0, 1, 0], haze: "#ffffff", sky: [1, 1, 1], direct: [0, 0, 0] };
export const setDay = ({ sun, haze, sky, direct }) => Object.assign(DAY, { sun, haze, sky, direct });

export const rng = seed => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const lin = hex => { const c = new THREE.Color(hex).convertSRGBToLinear(); return [c.r, c.g, c.b]; };
export const mul = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
// baked daylight for a surface facing (nx,ny,nz): cool sky fill plus warm sun
export function light(c, nx, ny, nz) {
  const S = DAY.sun, A = DAY.sky, B = DAY.direct, d = Math.max(0, nx * S[0] + ny * S[1] + nz * S[2]);
  return [c[0] * (A[0] + B[0] * d), c[1] * (A[1] + B[1] * d), c[2] * (A[2] + B[2] * d)];
}

/* ── geometry builder ── */
export class Build {
  constructor() { this.p = []; this.u = []; this.c = []; this.i = []; }
  get n() { return this.p.length / 3; }
  v(x, y, z, c, u = 0, w = 0) { this.p.push(x, y, z); this.c.push(c[0], c[1], c[2]); this.u.push(u, w); return this.n - 1; }
  // corners in order a b c d around the face; one colour or four
  quad(a, b, c, d, col, uv, cols) {
    const k = this.n, q = [a, b, c, d];
    for (let j = 0; j < 4; j++) this.v(q[j][0], q[j][1], q[j][2], cols ? cols[j] : col, uv ? uv[j][0] : 0, uv ? uv[j][1] : 0);
    this.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  // box centred at (x,y,z), size along its own forward/up/right, turned to heading h
  box(x, y, z, len, hgt, wid, h, col, bottom) {
    const fx = Math.cos(h) * len / 2, fz = -Math.sin(h) * len / 2, rx = Math.sin(h) * wid / 2, rz = Math.cos(h) * wid / 2, u = hgt / 2;
    const P = (a, b, c) => [x + fx * a + rx * c, y + u * b, z + fz * a + rz * c];
    const nf = [Math.cos(h), 0, -Math.sin(h)], nr = [Math.sin(h), 0, Math.cos(h)];
    this.quad(P(1, -1, 1), P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), light(col, ...nf));
    this.quad(P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), P(-1, 1, -1), light(col, -nf[0], 0, -nf[2]));
    this.quad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1), light(col, ...nr));
    this.quad(P(1, -1, -1), P(-1, -1, -1), P(-1, 1, -1), P(1, 1, -1), light(col, -nr[0], 0, -nr[2]));
    this.quad(P(-1, 1, 1), P(1, 1, 1), P(1, 1, -1), P(-1, 1, -1), light(col, 0, 1, 0));
    if (bottom) this.quad(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1), mul(col, 0.45));
  }
  mesh(mat, name, order = 0) {
    if (!this.i.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(this.u, 2));
    g.setIndex(this.n > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1));
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.name = name; m.renderOrder = order; m.matrixAutoUpdate = false;
    return m;
  }
}

export function canvas(w, h, draw, repeat, srgb = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
