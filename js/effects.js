// Skid marks, tyre smoke, gravel and grass dust, sparks and slipstream streaks. Everything is pooled: nothing is
// allocated while racing. Four draw calls at most, two of them additive. Call update() before race.events is emptied.
const THREE = window.THREE;

const MARKS = 1800, PUFFS = 260, SPARKS = 120, STREAKS = 36, CARS = 16;

export function createEffects(track, { streaks = true } = {}) {
  const group = new THREE.Group(); group.name = "effects";
  const dyn = (n, size) => new THREE.BufferAttribute(new Float32Array(n * size), size).setUsage(THREE.DynamicDrawUsage);
  const object = (Type, geo, mat, name, order) => { const o = new Type(geo, mat); o.name = name; o.frustumCulled = false; o.renderOrder = order; group.add(o); return o; };

  /* skid marks: a ring of quads */
  const mg = new THREE.BufferGeometry(), mp = dyn(MARKS * 4, 3), mc = dyn(MARKS * 4, 4), index = new Uint16Array(MARKS * 6);
  for (let k = 0; k < MARKS; k++) index.set([0, 1, 2, 2, 1, 3].map(v => v + k * 4), k * 6);
  mg.setAttribute("position", mp); mg.setAttribute("color", mc); mg.setIndex(new THREE.BufferAttribute(index, 1));
  object(THREE.Mesh, mg, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }), "skids", -2);
  let mark = 0, dirtyLo = MARKS, dirtyHi = -1;
  const last = new Float32Array(CARS * 2 * 4), live = new Uint8Array(CARS * 2);      // previous mark edge per rear wheel
  function skid(slot, x, z, sx, sz, r, g, b, a) {                                    // (sx,sz) = half width across
    const o = slot * 4, x1 = x - sx, z1 = z - sz, x2 = x + sx, z2 = z + sz;
    if (live[slot]) {
      const len = Math.abs((x1 + x2 - last[o] - last[o + 2]) / 2) + Math.abs((z1 + z2 - last[o + 1] - last[o + 3]) / 2);
      if (len < 0.45) return;                                                        // wait for a segment worth drawing
      if (len < 8) {
        const v = mark * 4;
        mp.setXYZ(v, last[o], 0.022, last[o + 1]); mp.setXYZ(v + 1, last[o + 2], 0.022, last[o + 3]);
        mp.setXYZ(v + 2, x1, 0.022, z1); mp.setXYZ(v + 3, x2, 0.022, z2);
        for (let k = 0; k < 4; k++) mc.setXYZW(v + k, r, g, b, a);
        dirtyLo = Math.min(dirtyLo, mark); dirtyHi = Math.max(dirtyHi, mark); mark = (mark + 1) % MARKS;
      }
    }
    last[o] = x1; last[o + 1] = z1; last[o + 2] = x2; last[o + 3] = z2; live[slot] = 1;
  }

  /* smoke and dust: soft round sprites */
  const pg = new THREE.BufferGeometry(), pp = dyn(PUFFS, 3), pc = dyn(PUFFS, 4), ps = dyn(PUFFS, 1);
  pg.setAttribute("position", pp); pg.setAttribute("aColor", pc); pg.setAttribute("aSize", ps);
  const scale = { value: 400 };
  const puffs = object(THREE.Points, pg, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { scale },
    vertexShader: `attribute vec4 aColor; attribute float aSize; uniform float scale; varying vec4 vC;
      void main() { vC = aColor; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv;
        gl_PointSize = min(320.0, aSize * scale / -mv.z); vC.a *= smoothstep(1.2, 4.0, -mv.z); }`,
    fragmentShader: `varying vec4 vC;
      void main() { vec2 q = gl_PointCoord - 0.5; float a = vC.a * (1.0 - smoothstep(0.12, 0.5, length(q + 0.06 * sin(q.yx * 17.0))));
        if (a < 0.004) discard; gl_FragColor = vec4(vC.rgb * (1.0 - q.y * 0.25), a); }`,
  }), "smoke", 2);
  const size = new THREE.Vector2();
  puffs.onBeforeRender = (renderer, scene, camera) => { renderer.getDrawingBufferSize(size); scale.value = size.y * camera.projectionMatrix.elements[5] / 2; };
  const pv = new Float32Array(PUFFS * 3), age = new Float32Array(PUFFS), life = new Float32Array(PUFFS), grow = new Float32Array(PUFFS), alpha = new Float32Array(PUFFS);
  let puff = 0;
  function emit(x, y, z, vx, vy, vz, r, g, b, a, s, g1, t) {
    const i = puff; puff = (puff + 1) % PUFFS;
    pp.setXYZ(i, x, y, z); pc.setXYZW(i, r, g, b, a); ps.setX(i, s);
    pv[i * 3] = vx; pv[i * 3 + 1] = vy; pv[i * 3 + 2] = vz; age[i] = 0; life[i] = t; grow[i] = g1; alpha[i] = a;
  }

  /* sparks and speed streaks: additive lines */
  const lines = (n, name) => {
    const g = new THREE.BufferGeometry(), p = dyn(n * 2, 3), c = dyn(n * 2, 3); g.setAttribute("position", p); g.setAttribute("color", c);
    const o = object(THREE.LineSegments, g, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }), name, 3);
    return { o, p, c };
  };
  const spark = lines(SPARKS, "sparks"), sv = new Float32Array(SPARKS * 3), sage = new Float32Array(SPARKS).fill(9);
  let sp = 0, sparking = 0;
  const streak = lines(STREAKS, "streaks"), st = new Float32Array(STREAKS * 4);      // x, y, z, length in camera space
  const seed = i => { const a = Math.random() * 6.283, r = 1.6 + Math.random() * 3.6; st[i * 4] = Math.cos(a) * r * 1.5; st[i * 4 + 1] = Math.sin(a) * r * 0.75; st[i * 4 + 2] = -6 - Math.random() * 24; st[i * 4 + 3] = 1.5 + Math.random() * 2.5; };
  for (let i = 0; i < STREAKS; i++) seed(i);
  streak.o.visible = false; let draft = 0;

  function burst(x, z, force, vx, vz) {
    const n = 8 + (force * 30) | 0;
    for (let k = 0; k < n; k++) {
      const i = sp; sp = (sp + 1) % SPARKS;
      spark.p.setXYZ(i * 2, x, 0.35 + Math.random() * 0.4, z);
      sv[i * 3] = vx * 0.6 + (Math.random() - 0.5) * 14; sv[i * 3 + 1] = 1 + Math.random() * 6; sv[i * 3 + 2] = vz * 0.6 + (Math.random() - 0.5) * 14; sage[i] = Math.random() * 0.15;
    }
    sparking = 1;
  }

  const rate = new Float32Array(CARS), seen = new WeakSet();
  function car(c, n, dt) {
    const fx = Math.cos(c.h), fz = -Math.sin(c.h), rx = Math.sin(c.h), rz = Math.cos(c.h), speed = Math.abs(c.speed);
    const surf = c.surface, loose = surf === "grass" || surf === "gravel";
    const slide = Math.max(c.slip > 0.3 ? c.slip : 0, c.drifting ? 0.65 : 0, c.handbrake > 0.3 && speed > 6 ? 0.7 : 0, c.brake > 0.85 && speed > 45 ? 0.32 : 0, c.throttle > 0.9 && speed < 7 && speed > 0.5 ? 0.45 : 0);
    const marking = speed > 2 && (loose || slide > 0.28);
    for (let w = 0; w < 2; w++) {
      const slot = n * 2 + w, q = w ? 0.82 : -0.82, x = c.x - fx * 1.35 + rx * q, z = c.z - fz * 1.35 + rz * q;
      if (!marking) { live[slot] = 0; continue; }
      // across = at right angles to the way the car is travelling
      const v = Math.hypot(c.vx, c.vz), ax = v > 1 ? -c.vz / v : rx, az = v > 1 ? c.vx / v : rz, hw = loose ? 0.19 : 0.15;
      if (surf === "grass") skid(slot, x, z, ax * hw, az * hw, 0.07, 0.05, 0.02, 0.45);
      else if (surf === "gravel") skid(slot, x, z, ax * hw, az * hw, 0.2, 0.14, 0.07, 0.55);
      else skid(slot, x, z, ax * hw, az * hw, 0.004, 0.004, 0.005, Math.min(0.72, 0.2 + slide * 0.6));
    }
    const dust = loose && speed > 6, smoke = !loose && slide > 0.4 && speed > 3;
    if (!dust && !smoke) { rate[n] = 0; return; }
    rate[n] += dt * (dust ? 26 + speed * 0.8 : 46 * slide);
    while (rate[n] >= 1) {
      rate[n] -= 1;
      const q = Math.random() < 0.5 ? -0.85 : 0.85, x = c.x - fx * 1.6 + rx * q, z = c.z - fz * 1.6 + rz * q, j = () => (Math.random() - 0.5) * 1.6;
      if (smoke) emit(x, 0.25, z, c.vx * 0.22 + j(), 0.6 + Math.random() * 0.9, c.vz * 0.22 + j(), 0.8, 0.8, 0.82, 0.16 + slide * 0.2, 0.6, 3.2, 0.7 + Math.random() * 0.6);
      else if (surf === "gravel") emit(x, 0.25, z, c.vx * 0.3 + j(), 1 + Math.random() * 1.4, c.vz * 0.3 + j(), 0.88, 0.77, 0.56, 0.72, 1.0, 4.4, 0.8 + Math.random() * 0.8);
      else emit(x, 0.2, z, c.vx * 0.3 + j(), 0.7 + Math.random(), c.vz * 0.3 + j(), 0.6, 0.54, 0.32, 0.6, 0.7, 2.8, 0.6 + Math.random() * 0.6);
    }
  }

  function update(race, dt, camera) {
    const cars = race.cars;
    for (let n = 0; n < cars.length && n < CARS; n++) {
      const c = cars[n];
      if (Math.abs(c.x - camera.position.x) + Math.abs(c.z - camera.position.z) < 260) car(c, n, dt); else live[n * 2] = live[n * 2 + 1] = 0;
    }
    const ev = race.events;
    for (let k = 0; k < ev.length; k++) {
      const e = ev[k];
      if (e.type !== "hit" || seen.has(e)) continue;
      seen.add(e); burst(e.x, e.z, e.force, e.car ? e.car.vx : 0, e.car ? e.car.vz : 0);
    }
    if (dirtyHi >= 0) {
      for (const [a, size] of [[mp, 3], [mc, 4]]) { a.updateRange.offset = dirtyLo * 4 * size; a.updateRange.count = (dirtyHi - dirtyLo + 1) * 4 * size; a.needsUpdate = true; }
      dirtyLo = MARKS; dirtyHi = -1;
    }
    // puffs drift, swell and fade
    const drag = Math.exp(-2.2 * dt);
    for (let i = 0; i < PUFFS; i++) {
      if (age[i] >= life[i]) { if (pc.getW(i)) pc.setW(i, 0); continue; }
      age[i] += dt; const k = Math.max(0, 1 - age[i] / life[i]);
      pv[i * 3] *= drag; pv[i * 3 + 2] *= drag;
      pp.setXYZ(i, pp.getX(i) + pv[i * 3] * dt, pp.getY(i) + pv[i * 3 + 1] * dt, pp.getZ(i) + pv[i * 3 + 2] * dt);
      ps.setX(i, ps.getX(i) + grow[i] * dt); pc.setW(i, alpha[i] * k);
    }
    pp.needsUpdate = pc.needsUpdate = ps.needsUpdate = true;
    spark.o.visible = sparking > 0;
    if (sparking > 0) {
      let alive = 0;
      for (let i = 0; i < SPARKS; i++) {
        sage[i] += dt; const k = Math.max(0, 1 - sage[i] / 0.55);
        if (k) alive = 1;
        sv[i * 3 + 1] -= 16 * dt;
        const a = i * 2, x = spark.p.getX(a) + sv[i * 3] * dt, z = spark.p.getZ(a) + sv[i * 3 + 2] * dt; let y = spark.p.getY(a) + sv[i * 3 + 1] * dt;
        if (y < 0.03) { y = 0.03; sv[i * 3 + 1] *= -0.4; }
        spark.p.setXYZ(a, x, y, z); spark.p.setXYZ(a + 1, x - sv[i * 3] * 0.028, y - sv[i * 3 + 1] * 0.028, z - sv[i * 3 + 2] * 0.028);
        spark.c.setXYZ(a, 1.6 * k, 0.95 * k, 0.35 * k); spark.c.setXYZ(a + 1, 0.5 * k, 0.15 * k, 0);
      }
      sparking = alive; spark.p.needsUpdate = spark.c.needsUpdate = true;
    }
    // slipstream: air rushing past the camera
    const p = race.player, want = p && p.draft > 0.08 && p.speed > 20 ? Math.min(1, p.draft) : 0;
    draft += (want - draft) * Math.min(1, dt * 5);
    streak.o.visible = streaks && draft > 0.03;
    if (streak.o.visible) {
      streak.o.position.copy(camera.position); streak.o.quaternion.copy(camera.quaternion);
      for (let i = 0; i < STREAKS; i++) {
        const o = i * 4; st[o + 2] += p.speed * 0.9 * dt;
        if (st[o + 2] > -3) seed(i);
        const x = st[o], y = st[o + 1], z = st[o + 2], len = st[o + 3], k = draft * 0.32 * Math.min(1, (z + 30) / 10) * Math.min(1, (-3 - z) / 3 + 0.2);
        streak.p.setXYZ(i * 2, x, y, z); streak.p.setXYZ(i * 2 + 1, x, y, z - len);
        streak.c.setXYZ(i * 2, k * 0.8, k * 0.9, k); streak.c.setXYZ(i * 2 + 1, 0, 0, 0);
      }
      streak.p.needsUpdate = streak.c.needsUpdate = true;
    }
  }

  function clear() {
    mp.array.fill(0); mc.array.fill(0); mp.updateRange.count = mc.updateRange.count = -1; mp.needsUpdate = mc.needsUpdate = true;
    live.fill(0); life.fill(0); age.fill(0); pc.array.fill(0); pc.needsUpdate = true; sage.fill(9); spark.p.array.fill(0); spark.p.needsUpdate = true;
    mark = 0; dirtyLo = MARKS; dirtyHi = -1; sparking = 0; draft = 0; spark.o.visible = streak.o.visible = false; rate.fill(0);
  }
  spark.o.visible = false;
  return { group, update, clear };
}
