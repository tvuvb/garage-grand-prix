// The ghost: your best time trial lap, driven again beside you. Recording and playback run in Node; only haunt() needs three.js.
import { wrapAngle } from "./track.js";
const GAP = 0.1, CM = 100, ANGLE = 1e4;                       // seconds between samples; stored in centimetres and 1/10,000 rad

// One lap as text: the change since the sample before, three 16-bit numbers each, about 8 KB for a lap of Monza.
export function pack(list) {
  const a = new Int16Array(list.length), was = [0, 0, 0];
  // the first position does not fit in 16 bits as centimetres: it is kept apart, in `from`
  const from = [Math.round(list[0] * CM), Math.round(list[1] * CM), Math.round(list[2] * ANGLE)]; was.splice(0, 3, ...from);
  for (let i = 0; i < list.length; i++) { const k = i % 3, v = Math.round(list[i] * (k < 2 ? CM : ANGLE)); a[i] = v - was[k]; was[k] = v; }
  const b = new Uint8Array(a.buffer); let s = ""; for (let i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
  return { from, data: btoa(s) };
}
export function unpack({ from, data }) {
  const s = atob(data), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i);
  const a = new Int16Array(b.buffer), out = new Float32Array(a.length), was = [...from];
  for (let i = 0; i < a.length; i++) { const k = i % 3; was[k] += a[i]; out[i] = was[k] / (k < 2 ? CM : ANGLE); }
  return out;
}

// Call step(car) after every step of the race. `lap` is the last whole lap: { time, from, data }, or null if it was not recorded cleanly.
export function createRecorder() {
  let lap = 0, list = [], clean = true, t0 = 0, x0 = 0, z0 = 0, h0 = 0, h = 0;
  const add = (c, t, at) => { const f = t > t0 ? (at - t0) / (t - t0) : 1; list.push(x0 + (c.x - x0) * f, z0 + (c.z - z0) * f, h0 + (h - h0) * f); };
  const fill = (c, t, end) => { if (t - t0 > 0.5) clean = false; if (clean) while (list.length / 3 * GAP <= end) add(c, t, list.length / 3 * GAP); };
  const rec = { lap: null, step(c) {
    if (!c.sim.running) { lap = 0; return; }
    let t = c.lapTime;
    if (!lap) { lap = c.lap; list = []; clean = t < 0.1; t0 = 0; x0 = c.x - c.vx * t; z0 = c.z - c.vz * t; h0 = c.h; }
    h = h0 + wrapAngle(c.h - h0);                             // keeps counting past a full turn, so playback never spins
    if (c.lap !== lap) {
      const end = c.lastLap; fill(c, end + t, end - 1e-6); if (clean) add(c, end + t, end);
      rec.lap = clean ? { time: end, ...pack(list) } : null;
      lap = c.lap; list = []; clean = true; t0 -= end;
    }
    fill(c, t, t); t0 = t; x0 = c.x; z0 = c.z; h0 = h;
  } };
  return rec;
}

const curve = (a, b, c, d, t) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
// Where the ghost is `t` seconds into its lap. at() returns false before the start and after the finish.
export function createReplay(saved) {
  const p = unpack(saved), n = p.length / 3 - 1, time = saved.time;                    // the last sample is the finish line itself
  const pose = { x: 0, z: 0, h: 0, wheelSpin: 0, wheelSteer: 0, brake: 0, roll: 0, pitch: 0, bump: 0 };
  let was = -1;
  return { time, pose, at(t) {
    if (!(t >= 0 && t <= time)) { was = -1; return false; }
    const i = Math.min(n - 1, Math.floor(t / GAP)), t1 = i * GAP, t2 = i === n - 1 ? time : t1 + GAP, f = t2 > t1 ? (t - t1) / (t2 - t1) : 0;
    const a = Math.max(0, i - 1) * 3, b = i * 3, c = b + 3, d = Math.min(n, i + 2) * 3, even = i > 0 && i < n - 2, x = pose.x, z = pose.z;
    pose.x = even ? curve(p[a], p[b], p[c], p[d], f) : p[b] + (p[c] - p[b]) * f;
    pose.z = even ? curve(p[a + 1], p[b + 1], p[c + 1], p[d + 1], f) : p[b + 1] + (p[c + 1] - p[b + 1]) * f;
    pose.h = p[b + 2] + (p[c + 2] - p[b + 2]) * f;
    if (was >= 0 && t > was) pose.wheelSpin += Math.hypot(pose.x - x, pose.z - z) / 0.34;
    was = t; return true;
  } };
}

// Turn a car model into a ghost. show(pose, dt, camera, car): it fades out where it would sit in the player's car or fill the view.
export function haunt(model) {
  const THREE = window.THREE, solid = [], extra = [];
  for (const name of ["shadow", "glow"]) { const m = model.group.getObjectByName(name); if (m) m.visible = false; }
  model.group.traverse(m => { if (m.isMesh && m.visible) solid.push(m); });
  for (const m of solid) {
    Object.assign(m.material, { transparent: true, depthWrite: m.name === "wheels", opacity: 0 }); m.material.emissive?.setRGB(0.10, 0.34, 0.55); m.renderOrder = 4;
    if (m.name === "wheels") continue;                        // they turn in the shader, so a plain copy would not match
    const front = new THREE.Mesh(m.geometry, new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide })); front.renderOrder = 3; front.material.transparent = true;
    m.parent.add(front); extra.push(front);                   // depth first, so only its outside shows
  }
  const smooth = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
  model.group.visible = false; model.group.name = "ghost";
  return {
    group: model.group,
    show(pose, dt, camera, car) {
      const o = !pose ? 0 : 0.72 * smooth(2.5, 9, Math.hypot(pose.x - car.x, pose.z - car.z)) * smooth(3, 9, Math.hypot(pose.x - camera.position.x, pose.z - camera.position.z));
      if (!(model.group.visible = o > 0.02)) return;
      model.update(pose, dt); for (const m of solid) m.material.opacity = o;
    },
    dispose() { for (const m of extra) { m.parent.remove(m); m.material.dispose(); } model.dispose(); },
  };
}
