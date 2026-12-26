// Monza's grandstands: 10 m bays of the models baked by tools/blender/ (grandstand.py: the main one; tribune.py: the open steel ones),
// with a crowd that is never the same twice.
// Everything goes into the chunks' solid geometry. No THREE here, so the driving tests can count it.
import { rng, DAY } from "./scenery-kit.js";
import * as MAIN from "./models/grandstand.js";
import * as OPEN from "./models/tribune.js";

const lin = hex => [16, 8, 0].map(k => { const v = (hex >> k & 255) / 255; return v < 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
const { PERSON, PERSON_LO } = MAIN, BAND = 8;           // BAND: the palette index that takes the bay's own colour
const ROW = 14;                                         // seats across a bay
const model = (M, bands, suns) => ({ ...M, bands, suns, pal: M.PALETTE.map(lin), stride: 8 + suns.length });
const MODELS = { main: model(MAIN, [5, 4], [[0, 0, 1]]), open: model(OPEN, OPEN.BANDS, OPEN.SUNS) };
const SKIN = [0xd9a883, 0xc68d68, 0xa8714e, 0xe4bb98].map(lin), HAIR = [0x3a2a1e, 0x5d422b, 0x241c18, 0x8a6a42].map(lin), CAPS = [0xc8161d, 0xc8161d, 0xe8e4da].map(lin);
const NEAR = [0.34, 0.27, 0.18];                        // light thrown back by the sunlit track and verge

// daylight on colour c: the sky through what is open, the sun where it is seen, and warmth on what faces the track (or the ground)
function lit(c, nx, ny, nz, front, down, ao, sv) {
  const S = DAY.sun, sun = Math.max(0, nx * S[0] + ny * S[1] + nz * S[2]) * sv, a = 0.3 + 0.7 * ao, back = (0.75 * front + 0.45 * down + 0.12) * (0.45 + 0.55 * ao);
  return [0, 1, 2].map(k => c[k] * (DAY.sky[k] * a + DAY.direct[k] * sun + NEAR[k] * back));
}

// smooth noise 0..1 over (u, v), the same every time
const hash = (i, j) => { const n = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return n - Math.floor(n); };
function patch(u, v) {
  const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b);
  return (hash(i, j) * (1 - s) + hash(i + 1, j) * s) * (1 - t) + (hash(i, j + 1) * (1 - s) + hash(i + 1, j + 1) * s) * t;
}

// lap metres a..b on `side` of the track, `base` metres from the centre line. world(s, d) -> [x, 0, z]; kind: a key of MODELS
// paint: a colour in place of the models' green, for a circuit outside Italy
export function buildStand({ a, b, side, base, hi, world, chunkAt, shirts, seed, kind = "main", paint }) {
  const { V, PARTS, SEATS, bands, suns, stride } = MODELS[kind], pal = paint ? MODELS[kind].pal.map(c => c[1] > 2 * c[0] && c[1] > 1.5 * c[2] ? paint : c) : MODELS[kind].pal, seat = stride - 4;
  const R = rng(seed), bays = Math.round((b - a) / 10), len = (b - a) / bays, shirt = shirts.map(h => parseInt(h.slice(1), 16));
  const isRed = h => (h >> 16) > 2 * (h >> 8 & 255), reds = shirt.filter(isRed).map(lin), others = shirt.filter(h => !isRed(h)).map(lin);
  const pick = list => list[(R() * list.length) | 0], person = hi ? PERSON : PERSON_LO;
  for (let k = 0; k < bays; k++) {
    const s = a + k * len, B = chunkAt(s + len / 2).solid;
    // stretched between its two ends, front and back, so neighbours meet exactly
    const O = world(s, side * base), P = world(s + len, side * base), Oy = world(s, side * (base + 10)), Py = world(s + len, side * (base + 10));
    const mix = (k, x, y) => (O[k] * (1 - y) + Oy[k] * y) * (1 - x) + (P[k] * (1 - y) + Py[k] * y) * x;
    const fx = (P[0] - O[0]) / 10, fz = (P[2] - O[2]) / 10, yx = (Oy[0] - O[0]) / 10, yz = (Oy[2] - O[2]) / 10;
    // the baked sun closest to where the real one stands, seen from this bay
    const near = suns.map(q => DAY.sun[0] * (fx * q[0] + yx * q[1]) + DAY.sun[1] * q[2] + DAY.sun[2] * (fz * q[0] + yz * q[1])), sun = near.indexOf(Math.max(...near));
    const vertex = (x, y, z, c) => B.v(mix(0, x / 10, y / 10), z, mix(2, x / 10, y / 10), c);
    const shade = (c, nx, ny, nz, ao, sv) => lit(c, fx * nx + yx * ny, nz, fz * nx + yz * ny, Math.max(0, -ny), Math.max(0, -nz), ao, sv);
    function part(name) {
      const at = new Map();
      for (const i of PARTS[name]) {
        let j = at.get(i);
        if (j === undefined) {
          const [x, y, z, nx, ny, nz, m, ao] = V.slice(i * stride, i * stride + 8), sv = V[i * stride + 8 + sun], col = pal[m === BAND ? bands[(k + (side > 0 ? 1 : 0)) % bands.length] : m];
          at.set(i, j = vertex(x / 100, y / 100, z / 100, shade(col, nx / 127, ny / 127, nz / 127, ao / 255, sv / 255)));
        }
        B.i.push(j);
      }
    }
    part("bay"); if (hi) part("bayTrim"); if (!k) part("start"); if (k === bays - 1) part("end"); if (k % 2) part("flag");

    for (let n = 0; n < SEATS.length; n += seat) {
      const [sx, sy, sz, ao] = SEATS.slice(n, n + 4), sv = SEATS[n + 4 + sun], u = s + sx / 100, row = (n / seat / ROW) | 0;
      // calm from afar: empty seats and red fans both come in patches
      const empty = patch(u / 3.1 + 40, row / 1.7) > 0.7 ? 0.62 : 0.08, skip = R(), red = patch(u / 6.5, row / 3.2) + (R() - 0.5) * 0.16 > 0.59;
      if (skip < (hi ? empty : 0.2 + empty * 0.7)) continue;
      const bright = 0.86 + R() * 0.26, wide = 0.92 + R() * 0.16, tall = 0.9 + R() * 0.2, lean = (R() - 0.5) * 0.2, tip = (R() - 0.4) * 0.22, move = (R() - 0.5) * 0.1;
      const cols = [pick(red ? reds : others), pick(SKIN), R() < (red ? 0.34 : 0.14) ? pick(CAPS) : pick(HAIR)].map(c => c.map(v => v * bright));
      const first = B.n, p = person.v;
      for (let i = 0; i < p.length; i += 7) {
        const x = p[i] / 100, y = p[i + 1] / 100, z = p[i + 2] / 100;
        vertex(sx / 100 + move + x * wide + lean * z, sy / 100 + y + tip * z, sz / 100 + z * tall,
          shade(cols[p[i + 6]], p[i + 3] / 127, p[i + 4] / 127, p[i + 5] / 127, ao / 255, sv / 255));
      }
      for (const i of person.i) B.i.push(first + i);
    }
  }
}
