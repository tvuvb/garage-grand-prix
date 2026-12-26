// The racing line on the road, with help for braking: red where you have to brake, amber where you ease off, green where you can go.
// It looks at this car and at how fast you are going now, so red starts where *you* must brake and turns green once you are slow enough.
// lineGuide() and warn() are plain maths and run in Node; createLine() draws. The shader does the same sum as warn(): change both together.
import { racingLine, speedProfile } from "./ai.js";
import { driveForce, prepare } from "./physics.js";

// a little slower through the corners and gentler on the brakes than the car can manage, because a thumb is not a computer
const MARGIN = { corner: 0.95, brake: 0.66 };
const SLOWING = -2, SMALL = 5;                                // m/s²: from here on the car has to slow down · m/s: a smaller drop only needs a lift

// Per track sample: v = speed to aim for, peak = speed where the slowing down begins (0 = not slowing), kind = 2 brake, 1 lift or bend, 0 straight
export function lineGuide(T, spec) {
  const { v, a } = speedProfile(T, spec, MARGIN), k0 = racingLine(T).k, n = T.n, slow = Uint8Array.from(a, q => q < SLOWING ? 1 : 0);
  const peak = new Float32Array(n), kind = new Uint8Array(n);
  for (let i = 0; i < n; i++) if (!slow[i] && slow[(i + n - 1) % n]) { let q = 1; while (q < 5 && !slow[(i + q) % n]) q++; if (q < 5) for (let k = 0; k < q; k++) slow[(i + k) % n] = 1; }      // one long zone, not crumbs
  let first = 0; while (first < n && (slow[first] || !slow[(first + 1) % n])) first++;
  for (let k = 1; k <= n; k++) {
    const i = (first + k) % n;
    if (!slow[i]) { kind[i] = Math.abs(k0[i]) > 1 / 400 ? 1 : 0; continue; }          // in a bend, the way out included: amber while too fast to hold it
    let len = 1, low = v[i]; while (len < n && slow[(i + len) % n]) { low = Math.min(low, v[(i + len) % n]); len++; }
    for (let q = 0; q < len; q++) { peak[(i + q) % n] = v[i]; kind[(i + q) % n] = v[i] - low > SMALL ? 2 : 1; }
    k += len - 1;
  }
  return { v, peak, kind };
}
// How hard this point of the line warns: 0 go .. 1 ease off .. 2 brake. u = speed now, pull = m/s² the car gains, ahead = metres to the point.
export function warn(G, i, u, pull, ahead) {
  const there = Math.min(Math.sqrt(u * u + 2 * pull * Math.max(ahead, 0)), G.peak[i] || u), over = there - G.v[i];
  return Math.min(1, Math.max(0, G.peak[i] ? (over - 0.3) / 1.2 : over + 0.2)) * G.kind[i];
}
// what the car gains with the throttle down, or nothing while it brakes
export function pullNow(car) { const P = prepare(car.spec), u = Math.max(car.speed, 0); return car.brake > 0.1 ? 0 : Math.max(0, Math.min(driveForce(P, u), P.muX * 8) - P.cd * u * u); }

const HALF = 0.65, FAR = 330;                                 // half width of the ribbon and the furthest it is drawn, metres

export function createLine(track, spec) {
  const THREE = window.THREE, n = track.n, L = racingLine(track), G = lineGuide(track, spec), more = Math.ceil(FAR / track.step) + 2, m = n + more;      // the first part again at the end, so the lap has no seam
  const pos = new Float32Array(m * 6), info = new Float32Array(m * 8), side = new Float32Array(m * 2), index = new Uint16Array((m - 1) * 6);
  for (let k = 0; k < m; k++) {
    const i = k % n, sx = Math.sin(track.h[i]), cx = Math.cos(track.h[i]);
    for (let e = 0; e < 2; e++) {
      const v = k * 2 + e, d = L.off[i] + (e ? HALF : -HALF);
      pos.set([track.x[i] + sx * d, 0.02, track.z[i] + cx * d], v * 3); info.set([k * track.step, G.v[i], G.peak[i], G.kind[i]], v * 4); side[v] = e ? 1 : -1;
    }
    if (k < m - 1) index.set([0, 1, 2, 2, 1, 3].map(q => q + k * 2), k * 6);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("info", new THREE.BufferAttribute(info, 4)); geo.setAttribute("side", new THREE.BufferAttribute(side, 1)); geo.setIndex(new THREE.BufferAttribute(index, 1));
  const u = { at: { value: 0 }, speed: { value: 0 }, pull: { value: 0 }, far: { value: FAR } };
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: u,
    vertexShader: `attribute vec4 info; attribute float side; uniform float at, speed, pull; varying float vSide, vAlong, vAhead, vWarn;
      void main() {
        float ahead = info.x - at, there = min(sqrt(speed * speed + 2.0 * pull * max(ahead, 0.0)), info.z > 0.0 ? info.z : speed), over = there - info.y;
        vWarn = clamp(info.z > 0.0 ? (over - 0.3) / 1.2 : over + 0.2, 0.0, 1.0) * info.w;
        vSide = side; vAlong = info.x; vAhead = ahead; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    // green is a thin row of arrow heads, red a wide solid band: the shape says it too, for eyes that mix up red and green
    fragmentShader: `uniform float far; varying float vSide, vAlong, vAhead, vWarn;
      void main() {
        float hard = clamp(vWarn, 0.0, 1.0), wide = mix(0.6, 1.0, hard), x = abs(vSide), full = mix(0.5, 0.86, hard);
        float edge = 1.0 - smoothstep(wide - 0.18, wide, x), arrows = 1.0 - step(full, fract((vAlong + x * 0.9) / 3.0));
        float a = edge * mix(arrows, full, smoothstep(45.0, 110.0, vAhead)) * smoothstep(1.5, 7.0, vAhead) * (1.0 - smoothstep(far * 0.7, far, vAhead)) * mix(0.75, 0.9, hard);
        if (a < 0.01) discard;
        vec3 c = mix(mix(vec3(0.16, 0.86, 0.62), vec3(1.0, 0.72, 0.12), hard), vec3(0.96, 0.16, 0.10), clamp(vWarn - 1.0, 0.0, 1.0));
        gl_FragColor = vec4(c, a);
      }`,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.name = "line"; mesh.frustumCulled = false; mesh.renderOrder = -2;      // under the cars' shadows
  return {
    mesh,
    update(car, dt) {
      if (!(mesh.visible = !car.finished)) return;
      const s = car.track.s; u.at.value = s; u.speed.value = Math.max(car.speed, 0); u.pull.value += (pullNow(car) - u.pull.value) * (1 - Math.exp(-dt / 0.25));
      const far = u.far.value = Math.min(FAR, 110 + u.speed.value * 2.4), from = Math.min(n - 1, Math.floor(s / track.step));
      geo.setDrawRange(from * 6, Math.ceil(far / track.step) * 6);
    },
    dispose() { geo.dispose(); mat.dispose(); },
  };
}
