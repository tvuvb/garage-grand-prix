// Car models for the race and the showroom, made by the garage engine (garage/car3d.js) and merged into a few meshes:
// hi: paint, everything else, wheels, shadow (+ livery / headlamp covers) · lo: body, wheels, shadow.
// The four wheels live in one mesh; a vertex shader spins and steers each about its own hub, so calipers stay put.
// A car with a sculpted model in models/ (packed by tools/blender/carpack.py) uses that instead, at both levels of detail.
import { carById } from "./cars.js";
const THREE = window.THREE;

const PORSCHE = "german-porsche-911-gt3-rs-white-black-accents-2022-1";
const RECORDS = {
  gt3rs: { brand: "Porsche", model: "911", spec: "GT3 RS", color: "White", detail: "Black Accents", year: 2022, premium: true, gen: "992", level: "german", id: PORSCHE },
  murcielago: { brand: "Lamborghini", model: "Murcielago", spec: "LP670-4SV", color: "Grey", detail: "Dark Steel W/ Orange Livery", year: "2009", level: "italian" },
  amggt: { brand: "Mercedes-Benz", model: "AMG", spec: "GT 63 Pro", color: "Grey", detail: "black wheels and black accents", finish: "Metallic", year: 2025, premium: true, level: "german" },
  p1gtr: { brand: "McLaren", model: "P1", spec: "GTR", color: "White", detail: "black lower body and roof, P1 GTR side graphics", finish: "Gloss", year: 2015, premium: true, level: "british" },
  one1: { brand: "Koenigsegg", model: "One:1", spec: "", color: "Grey", detail: "Black Accents", year: 2014, premium: true, level: "world" },
};
const PAINT = new Set(["paint", "two", "paint2v", "stripe", "side", "lower", "accent", "accent2", "orange"]);
let porsche = null, outdoorEnv = null;

/* ── sculpted models ── */
const MODELS = { one1: "./models/one1.js", murcielago: "./models/murcielago.js", p1gtr: "./models/p1gtr.js", amggt: "./models/amggt.js" }, packed = {};
// if it can't be had, the car built from the garage engine stands in
async function loadPacked(id) {
  if (typeof DecompressionStream !== "function") return;
  try {
    const { CAR, DATA } = await import(MODELS[id]);
    const s = atob(DATA), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
    const buf = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(), pad = n => n + (-n & 3);
    const list = CAR.parts.map(q => {
      let o = q.o; const p = new Int16Array(buf, o, q.v * 3), pos = new Float32Array(q.v * 3), nor = new Float32Array(q.v * 3), ao = new Uint8Array(q.v);
      o += pad(q.v * 6); const n = new Int8Array(buf, o, q.v * 4); o += q.v * 4;
      for (let v = 0; v < q.v; v++) { for (let k = 0; k < 3; k++) { pos[v * 3 + k] = p[v * 3 + k] / 10000; nor[v * 3 + k] = n[v * 4 + k] / 127; } ao[v] = Math.round(n[v * 4 + 3] * 255 / 127); }
      return { lod: q.lod, at: q.at, slot: q.n, sym: q.sym, pos, nor, ao, index: q.w === 2 ? new Uint16Array(buf, o, q.i) : new Uint32Array(buf, o, q.i) };
    });
    packed[id] = { head: CAR, list };
  } catch (e) { console.warn("car model", id, e.message); }
}

export async function loadModels() {
  const need = [["CAR_SPECS", "specs.js"], ["Car3D", "car3d.js"], ["Detail3D", "detail3d.js"]];
  for (const [name, file] of need) if (!window[name]) await new Promise((ok, no) => {
    const s = document.createElement("script"); s.src = new URL("../garage/" + file, import.meta.url).href; s.onload = ok; s.onerror = no; document.head.appendChild(s);
  });
  [porsche] = await Promise.all([window.Detail3D.load(PORSCHE), ...Object.keys(MODELS).map(loadPacked)]);   // null if it can't load: the light model stands in
}

/* ── merged geometry ── */
function Merge(extra) { this.p = []; this.n = []; this.c = []; this.s = []; this.i = []; this.extra = extra ? { aHub: [], aRot: [] } : null; this.a = []; this.count = 0; }
// append triangles of g (all, or those listed in tris) with one colour and surface [rough, metal, tail, lamp]
Merge.prototype.add = function (g, color, surf, opt = {}) {
  const P = g.attributes.position, zs = opt.wide || 1, N = g.attributes.normal, I = g.index ? g.index.array : null, tris = opt.tris, map = new Map(), hub = opt.hub;
  const count = tris ? tris.length * 3 : I ? I.length : P.count;
  for (let k = 0; k < count; k++) {
    const q = tris ? tris[(k / 3) | 0] * 3 + (k % 3) : k, v = I ? I[q] : q;
    let at = map.get(v);
    if (at === undefined) {
      map.set(v, at = this.count++);
      const flip = opt.flip ? -1 : 1;                       // turn a wheel to face the other side
      this.p.push(P.getX(v) * flip - (hub ? hub.cx || 0 : 0), P.getY(v) - (hub ? hub.cy || 0 : 0), P.getZ(v) * flip * zs - (hub ? hub.cz || 0 : 0));
      this.n.push(N.getX(v) * flip, N.getY(v), N.getZ(v) * flip);
      this.c.push(color.r, color.g, color.b); if (opt.mirror && opt.mirror(P.getX(v), P.getY(v), P.getZ(v))) this.s.push(surf[0], surf[1], surf[2], -1); else this.s.push(...surf);
      if (opt.ao) this.a.push(opt.ao[v], opt.carbon ? 255 : 0, opt.flake ? 255 : 0, 0);
      if (hub) { this.extra.aHub.push(hub.x, hub.y, hub.z); this.extra.aRot.push(opt.spin ? 1 : 0, hub.front ? 1 : 0); }
    }
    this.i.push(at);
  }
};
Merge.prototype.geometry = function () {
  if (!this.count) return null;
  const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.Float32BufferAttribute(a, n);
  g.setAttribute("position", F(this.p, 3)); g.setAttribute("normal", F(this.n, 3)); g.setAttribute("color", F(this.c, 3)); g.setAttribute("aSurf", F(this.s, 4));
  if (this.extra) for (const k in this.extra) g.setAttribute(k, F(this.extra[k], k === "aHub" ? 3 : 2));
  if (this.a.length) g.setAttribute("aAo", new THREE.Uint8BufferAttribute(this.a, 4, true));   // occlusion, carbon weave, metal flakes
  g.setIndex(this.count > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1));
  g.computeBoundingSphere();
  if (this.extra) g.boundingSphere.set(new THREE.Vector3(0, 0.4, 0), 3.2);   // positions are hub-relative
  return g;
};

const surfOf = (slot, m) => {
  const glass = slot === "glass";
  return [glass ? 0.07 : slot === "tyre" ? 0.85 : m.clearcoat ? m.roughness * 0.75 : m.roughness, glass ? 0.12 : m.metalness, slot === "tail" ? 1 : slot === "tail2" ? 2 : glass ? -1 : 0, slot === "lamp" ? 1 : slot === "mirror" ? -1 : 0];
};

// soft shadow on the road: dark under the car and round the tyres, fading out at the sides
let shadowTex = null;
function groundShadow(L, W) {
  if (!shadowTex) {
    const c = document.createElement("canvas"); c.width = 256; c.height = 128; const g = c.getContext("2d");
    const blob = (x, y, w, h, blur, a) => { g.save(); g.shadowColor = `rgba(0,0,0,${a})`; g.shadowBlur = blur; g.shadowOffsetX = 1000; g.fillStyle = "#000"; g.fillRect(x - 1000, y, w, h); g.restore(); };
    blob(26, 26, 204, 76, 24, 0.55); blob(34, 34, 188, 60, 12, 0.8);
    for (const x of [62, 186]) for (const y of [30, 86]) blob(x - 14, y, 28, 12, 7, 0.75);
    shadowTex = new THREE.CanvasTexture(c);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(L * 1.2, W * 1.4), new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false, opacity: 0.95, polygonOffset: true, polygonOffsetFactor: -4 }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.025; m.renderOrder = -1; m.name = "shadow"; return m;
}
// soft red light round the tail lamps, seen only while braking: a disc fading to nothing at its edge
function halos(list) {
  if (!list || !list.length) return null;
  const pos = [], col = [], n = 14, g = new THREE.BufferGeometry();
  for (const [x, y, z, rz, ry] of list) for (let i = 0; i < n; i++) for (const [r0, r1, c0, c1] of [[0, 0.3, 0.26, 0.15], [0.3, 0.6, 0.15, 0.045], [0.6, 1, 0.045, 0]]) {
    const a = i / n * Math.PI * 2, b = (i + 1) / n * Math.PI * 2, at = (r, t, c) => { pos.push(x, y + ry * r * Math.sin(t), z + rz * r * Math.cos(t)); col.push(c, c * 0.05, c * 0.03); };
    at(r0, a, c0); at(r1, a, c1); at(r1, b, c1); at(r0, a, c0); at(r1, b, c1); at(r0, b, c0);
  }
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  return g;
}
// the detailed Porsche: lift the lower corners of the rear bumper so the wide tyres show behind it
function raise(g) {
  const P = g.attributes.position, A = P.array.slice(), ease = t => (t = Math.max(0, Math.min(1, t)), t * t * (3 - 2 * t));
  for (let i = 0; i < A.length; i += 3) {
    const k = ease((-1.40 - A[i]) / 0.16) * ease((Math.abs(A[i + 2]) - 0.58) / 0.36), top = 0.62;
    if (A[i + 1] < 0.2 && k > 0) { const z = Math.abs(A[i + 2]); if (z > 0.62) A[i + 2] = Math.sign(A[i + 2]) * (0.62 + (z - 0.62) * 0.12); }   // the flat floor stays between the tyres
    else if (k > 0 && A[i + 1] < top) A[i + 1] = top - (top - A[i + 1]) * (1 - 0.40 * k);
  }
  const o = new THREE.BufferGeometry(); o.setAttribute("position", new THREE.BufferAttribute(A, 3)); o.setAttribute("normal", g.attributes.normal); o.setIndex(g.index); return o;
}

// one stored part as a geometry; side -1 mirrors it across the car (and turns its triangles back the right way out)
function piece(q, side) {
  let pos = q.pos, nor = q.nor, index = q.index;
  if (side < 0) {
    pos = pos.slice(); nor = nor.slice(); index = index.slice();
    for (let i = 2; i < pos.length; i += 3) { pos[i] = -pos[i]; nor[i] = -nor[i]; }
    for (let i = 0; i < index.length; i += 3) { index[i + 1] = q.index[i + 2]; index[i + 2] = q.index[i + 1]; }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.BufferAttribute(nor, 3)); g.setIndex(new THREE.BufferAttribute(index, 1)); return g;
}
function sculpted(model, lod) {
  const hi = lod === "hi", head = model.head, hubs = head.hubs;
  const paint = new Merge(), body = new Merge(), wheels = new Merge(true), cover = new Merge();
  for (const q of model.list) {
    if (q.lod !== lod || q.slot === "cover" && !hi) continue;                 // rivals do without the clear covers: one draw call less
    const m = head.mats[q.slot], color = new THREE.Color(m.c).convertSRGBToLinear(), surf = surfOf(q.slot, { roughness: m.r, metalness: m.m });
    if (q.slot !== "glass") surf[0] = m.r;
    const opt = { ao: q.ao, carbon: m.carbon, flake: m.flake };
    if (q.at === "body") {
      const into = q.slot === "cover" ? cover : hi && m.paint ? paint : body;
      for (const side of q.sym ? [1, -1] : [1]) into.add(piece(q, side), color, surf, opt);
    } else {
      const h = q.at === "wf" ? hubs.f : hubs.r;
      for (const side of [1, -1]) wheels.add(piece(q, side), color, surf, Object.assign({ hub: { x: h[0], y: h[1], z: side * h[2], front: q.at === "wf" }, spin: q.slot !== "caliper" }, opt));
    }
  }
  const glass = cover.geometry();
  return { paint: paint.geometry(), body: body.geometry(), wheels: wheels.geometry(), glow: halos(head.glow), cover: glass ? [glass] : [], foot: head.foot, L: head.L, W: head.W, wsX: head.wsX, packed: true };
}

/* ── one car's geometry, shared by every copy of it ── */
const cache = new Map();
function parts(id, lod) {
  const key = id + "|" + lod; let v = cache.get(key); if (v) return v;
  const Car3D = window.Car3D, hi = lod === "hi";
  const look = Object.assign(Car3D.look(RECORDS[id]), { livery: null, number: null, side: null });       // graphics are part of the shape (car3d.js section 5b)
  if (packed[id]) return finish(key, Object.assign(sculpted(packed[id], lod), { look }));
  const detailed = hi && id === "gt3rs" && porsche;
  const paint = new Merge(), body = new Merge(), wheels = new Merge(true), cover = [];
  const mat = slot => detailed ? Car3D.detailMat(slot, look) : Car3D.material(slot, look);
  const addBody = (slot, g, tris) => {
    const m = mat(slot);
    (hi && PAINT.has(slot) ? paint : body).add(g, m.color, surfOf(slot, m), { tris, mirror: detailed ? (x, y, z) => x > 0 && x < 1.3 && y > 0.86 && Math.abs(z) > 0.80 : null });   // door mirrors are left out of the driver's view
  };
  let L, W, wsX, foot, glow = [];
  if (detailed) {
    L = porsche.L; W = porsche.W; wsX = -9; foot = 0.72;
    const S = porsche.slots, T = S.tyre.attributes.position, box = [0, 1, 2, 3].map(() => new THREE.Box3()), p = new THREE.Vector3();
    const quad = (x, z) => (x > 0 ? 0 : 2) + (z > 0 ? 0 : 1);
    for (let i = 0; i < T.count; i++) { p.fromBufferAttribute(T, i); box[quad(p.x, p.z)].expandByPoint(p); }
    const hubs = box.map((b, i) => { const c = b.getCenter(new THREE.Vector3()); return { x: c.x, y: c.y, z: c.z, cx: c.x, cy: c.y, cz: c.z, front: i < 2, r: (b.max.x - b.min.x) / 2 }; });
    const G = S.glass.attributes.position; for (let i = 0; i < G.count; i++) wsX = Math.max(wsX, G.getX(i));
    glow = [[-L / 2 - 0.02, 0.745, 0, 0.9, 0.1]];
    for (const slot in S) {
      const g = slot === "paint" || slot === "black" || slot === "dark" ? raise(S[slot]) : S[slot];
      if (slot === "cover") { cover.push(g); continue; }
      const whole = slot === "tyre" || slot === "rim" || slot === "disc" || slot === "caliper", reach = slot === "dark" ? 0.27 : slot === "steel" ? 0.11 : 0;
      if (!whole && !reach) { addBody(slot, g); continue; }
      const I = g.index.array, P = g.attributes.position, mine = [[], [], [], []], rest = [];
      for (let t = 0; t < I.length / 3; t++) {
        let x = 0, y = 0, z = 0;
        for (let k = 0; k < 3; k++) { const v = I[t * 3 + k]; x += P.getX(v) / 3; y += P.getY(v) / 3; z += P.getZ(v) / 3; }
        const q = quad(x, z), h = hubs[q];
        if (whole || Math.hypot(x - h.x, y - h.y) < reach && Math.abs(z - h.z) < 0.12) mine[q].push(t); else rest.push(t);
      }
      const m = mat(slot);
      mine.forEach((tris, q) => tris.length && wheels.add(g, m.color, surfOf(slot, m), { tris, hub: hubs[q], spin: slot !== "caliper" }));
      if (rest.length) addBody(slot, g, rest);
    }
  } else {
    const g = Car3D.geometry(look, lod, true);
    L = g.L; W = g.W; wsX = g.wsX; foot = g.foot; glow = g.glow || [];
    for (const slot in g.slots) {
      if (!hi && slot === "shut") continue;
      addBody(slot, g.slots[slot]);
    }
    for (const w of g.wheels) for (const slot in g.wheelSet) {
      const m = mat(slot);
      // wide rear tyres grow inwards: the outer face stays where it is
      wheels.add(g.wheelSet[slot], m.color, surfOf(slot, m), { hub: { x: w.x, y: w.y, z: w.z - Math.sign(w.z) * w.r * 0.38 * (w.wide - 1), front: w.front }, flip: w.flip, wide: w.wide, spin: slot !== "caliper" });
    }
  }
  return finish(key, { paint: paint.geometry(), body: body.geometry(), wheels: wheels.geometry(), glow: halos(glow), cover, foot, L, W, wsX, look, detailed });
}
function finish(key, v) {
  // for the driver's view: height of the bonnet at the foot of the windscreen, and of the front wings
  let cut = 0.5, wing = 0.5;
  for (const g of [v.paint, v.body]) if (g) { const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i) - v.wsX, y = P.getY(i), z = Math.abs(P.getZ(i)); if (x > -0.02 && x < 0.16 && z < 0.3 && y < 1.08) cut = Math.max(cut, y); if (x > 0.05 && z > 0.6 && y < 1.08) wing = Math.max(wing, y); } }
  v.cutY = cut; v.wingY = wing;
  cache.set(key, v);
  return v;
}

/* ── materials ── */
// Packed cars only (ao 1, or 2 close up): baked shade, and close up a carbon weave and metal flakes worked out per pixel from
// where the point is on the part, fading to their average before they are finer than the screen.
const WEAVE = `float ggTone = 1.0;
{
  vec3 dp = fwidth(vTexP); float px = max(dp.x, max(dp.y, dp.z));              // metres a pixel
  if (vAo.y > 0.5) {                                                          // 2x2 twill, 6 mm tows
    vec3 an = abs(vTexN);
    vec2 q = (an.y >= an.x && an.y >= an.z ? vTexP.xz : an.z >= an.x ? vTexP.xy : vTexP.zy) / 0.006, f = fract(q);
    float warp = step(mod(floor(q.x) + floor(q.y), 4.0), 1.5), fade = 1.0 - smoothstep(0.25, 0.7, px / 0.006);
    float tow = mix(0.65, 1.35, warp) * (0.6 + 0.628 * sin(3.14159 * mix(f.y, f.x, warp)));   // averages 1
    ggTone = mix(1.0, tow, fade);
    diffuseColor.rgb = max(diffuseColor.rgb * ggTone + 0.006 * (ggTone - 1.0), 0.0);
    roughnessFactor += mix(0.06, -0.06, warp) * fade;
  }
  if (vAo.z > 0.5) {                                                          // flakes, 4 mm
    float fade = 1.0 - smoothstep(0.35, 1.0, px / 0.004);
    vec3 h = fract(floor(vTexP / 0.004 + 0.37) * vec3(0.1031, 0.1030, 0.0973)); h += dot(h, h.yxz + 33.33); h = fract((h.xxy + h.yxx) * h.zyx) - 0.5;
    diffuseColor.rgb *= 1.0 + 0.16 * h.x * fade;
    normal = normalize(normal + h * 0.07 * fade);
  }
}
`;
const SHADE = `{
  float so = mix(1.0, vAo.x, 0.85), d = mix(1.0, vAo.x, 0.25);
  reflectedLight.indirectDiffuse *= vAo.x; reflectedLight.indirectSpecular *= so; clearcoatSpecular *= so;
  reflectedLight.directDiffuse *= d; reflectedLight.directSpecular *= d;
}
`;
function patch(m, uniforms, wheel, ao = 0) {
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uniforms);
    const vs = "attribute vec4 aSurf;\nvarying vec4 vSurf;\nvarying vec3 vLocal;\n" + (wheel ? `attribute vec3 aHub; attribute vec2 aRot; uniform float uSpin, uSteer;
      vec3 turn(vec3 p) {
        if (aRot.x > 0.5) { float c = cos(uSpin), s = sin(uSpin); p.xy = vec2(c * p.x + s * p.y, c * p.y - s * p.x); }
        if (aRot.y > 0.5) { float c = cos(uSteer), s = sin(uSteer); p.xz = vec2(c * p.x - s * p.z, s * p.x + c * p.z); }
        return p;
      }\n` : "");
    sh.vertexShader = vs + sh.vertexShader
      .replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\n" + (wheel ? "objectNormal = turn(objectNormal);" : ""))
      .replace("#include <begin_vertex>", "#include <begin_vertex>\n" + (wheel ? "transformed = turn(transformed) + aHub;\n" : "") + "vSurf = aSurf; vLocal = transformed;");
    sh.fragmentShader = "uniform float uBrake; uniform vec4 uCut; varying vec4 vSurf; varying vec3 vLocal;\n" + sh.fragmentShader
      .replace("void main() {", "void main() {\nif (uCut.x > 0.5 && vLocal.x < uCut.y && (abs(vLocal.z) < uCut.z || vLocal.x < uCut.w)) discard;\nif (uCut.x > 0.5 && vSurf.w < -0.5) discard;")
      .replace("#include <roughnessmap_fragment>", "float roughnessFactor = vSurf.x;")
      .replace("#include <metalnessmap_fragment>", "float metalnessFactor = vSurf.y;")
      .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\nif (vSurf.z < -0.5) { reflectedLight.indirectSpecular *= 0.4; reflectedLight.directDiffuse *= 0.3; reflectedLight.indirectDiffuse *= 0.4; }")
      .replace("#include <emissivemap_fragment>", `float core = step(1.5, vSurf.z), lens = step(0.5, vSurf.z) - core;
        totalEmissiveRadiance += lens * mix(vec3(0.045, 0.0, 0.001), vec3(0.62, 0.0, 0.004), uBrake) + core * mix(vec3(0.42, 0.006, 0.008), vec3(2.3, 0.09, 0.07), uBrake) + diffuseColor.rgb * max(vSurf.w, 0.0) * 0.55;
        diffuseColor.rgb *= 1.0 - 0.55 * step(0.5, vSurf.z);`);
    if (!ao) return;
    const vary = "varying vec4 vAo; varying vec3 vTexP, vTexN;\n", after = (a, code) => { sh.fragmentShader = sh.fragmentShader.replace(a, a + "\n" + code); };
    sh.vertexShader = "attribute vec4 aAo;\n" + vary + sh.vertexShader.replace("vSurf = aSurf;", "vSurf = aSurf; vAo = aAo; vTexP = position; vTexN = normal;");
    sh.fragmentShader = vary + sh.fragmentShader;
    after("#include <lights_fragment_end>", SHADE);
    if (ao > 1) {
      sh.fragmentShader = sh.fragmentShader.replace("#include <lights_physical_fragment>", WEAVE + "#include <lights_physical_fragment>");
      after("#include <lights_fragment_end>", "reflectedLight.directSpecular *= ggTone; reflectedLight.indirectSpecular *= ggTone;");
    }
  };
  m.customProgramCacheKey = () => (wheel ? "gg-wheel" : "gg-body" + m.type) + (ao ? "-ao" + ao : "");
  return m;
}

// sky, warm horizon and dark ground, for reflections out on the track (equirectangular; the renderer filters it itself)
function outdoor() {
  if (outdoorEnv) return outdoorEnv;
  const c = document.createElement("canvas"); c.width = 512; c.height = 256;
  const g = c.getContext("2d"), sky = g.createLinearGradient(0, 0, 0, 256);
  for (const [t, col] of [[0, "#6f96cf"], [0.3, "#a9c2e2"], [0.47, "#f3e6cf"], [0.5, "#c9c3a8"], [0.515, "#33402a"], [0.62, "#2c2f2b"], [1, "#4a4a48"]]) sky.addColorStop(t, col);
  g.fillStyle = sky; g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#3d4a30"; for (let x = 0; x < 512; x += 9) { const h = 8 + 12 * Math.abs(Math.sin(x * 1.7)); g.fillRect(x, 130 - h, 7, h); }
  const sun = g.createRadialGradient(232, 84, 0, 232, 84, 34); sun.addColorStop(0, "#ffffff"); sun.addColorStop(0.35, "#fff0c8"); sun.addColorStop(1, "rgba(255,230,180,0)");
  g.fillStyle = sun; g.fillRect(190, 44, 84, 80);
  g.fillStyle = "rgba(255,255,255,0.85)"; g.fillRect(20, 58, 150, 9); g.fillRect(330, 70, 120, 7);   // long highlights along the paint
  outdoorEnv = new THREE.CanvasTexture(c); outdoorEnv.mapping = THREE.EquirectangularReflectionMapping; outdoorEnv.encoding = THREE.sRGBEncoding;
  return outdoorEnv;
}

/* ── driver's view: a light cockpit built round the driver's eye (dash, wheel, small screen, pillars): 4 draw calls ──
   reach / drop: how far ahead of and below the eye the foot of the windscreen sits · round / yoke steering wheel · lip: accent line */
const CABINS = {
  one1: { reach: 0.86, drop: 0.345, weave: 1, dash: 0.030, lip: "#F2690D", mark: "#F2690D", spoke: "#2a2c30", hood: 0.035, face: "#ff9a3c" },
  gt3rs: { reach: 0.85, drop: 0.325, weave: 0, dash: 0.022, lip: "#F0B800", mark: "#F0B800", spoke: "#1c1d20", hood: 0.045, tall: 0.35, face: "#ffd23c" },
  amggt: { reach: 0.86, drop: 0.335, weave: 0, dash: 0.026, lip: "#B9BEC4", mark: "#D8DBDF", spoke: "#9a9fa5", hood: 0.020, wide: 0.17, tall: 0.50, face: "#e8eef5" },
  murcielago: { reach: 0.88, gap: 0.275, drop: 0.38, weave: 0, dash: 0.024, lip: "#F2690D", mark: "#F2690D", spoke: "#2a2c30", hood: 0.030, wide: 0.24, face: "#ff8a2c" },
  p1gtr: { reach: 0.86, drop: 0.345, weave: 1, dash: 0.022, lip: "#F2690D", mark: "#F2690D", spoke: "#141518", yoke: 1, hood: 0.0, face: "#5be08a" },
};
const T0 = Math.tan(35 * Math.PI / 180);                       // half height of the view the cockpit is drawn for (70 degrees)
function cabinTexture(weave) {
  const c = document.createElement("canvas"); c.width = c.height = 64; const g = c.getContext("2d");
  if (weave) for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const on = (x + y) % 4 < 2, l = g.createLinearGradient(x * 8, y * 8, x * 8 + (on ? 8 : 0), y * 8 + (on ? 0 : 8)); l.addColorStop(0, on ? "#d0d0d0" : "#808080"); l.addColorStop(0.5, on ? "#ffffff" : "#a0a0a0"); l.addColorStop(1, on ? "#d0d0d0" : "#808080"); g.fillStyle = l; g.fillRect(x * 8, y * 8, 8, 8); }
  else { g.fillStyle = "#e0e0e0"; g.fillRect(0, 0, 64, 64); for (let i = 0; i < 900; i++) { const v = 190 + (i * 7919 % 65); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(i * 5413 % 64, i * 3571 % 64, 1.5, 1.5); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}
// geometry collector: positions, colours, uv; normals are worked out from the shared grid
function Soup() { this.p = []; this.c = []; this.n = []; this.uv = []; this.i = []; }
Soup.prototype.grid = function (nu, nv, at, colour) {           // at(u, v) -> [x, y, z], u and v 0..1
  const base = this.p.length / 3, e = 1e-3;
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const u = i / nu, v = j / nv, p = at(u, v), a = at(Math.min(1, u + e), v), b = at(Math.max(0, u - e), v), c = at(u, Math.min(1, v + e)), d = at(u, Math.max(0, v - e));
    const x1 = a[0] - b[0], y1 = a[1] - b[1], z1 = a[2] - b[2], x2 = c[0] - d[0], y2 = c[1] - d[1], z2 = c[2] - d[2], n = [y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2], l = Math.hypot(...n) || 1, q = colour(u, v);
    this.p.push(...p); this.n.push(n[0] / l, n[1] / l, n[2] / l); this.c.push(...q); this.uv.push(p[2] * 9, (p[0] - p[1]) * 9);
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = base + j * (nu + 1) + i, b = a + 1, c = a + nu + 1; this.i.push(a, b, c, b, c + 1, c); }
};
Soup.prototype.add = function (g, col, m) {                     // a ready geometry in one colour
  if (m) g.applyMatrix4(m); const base = this.p.length / 3, P = g.attributes.position, N = g.attributes.normal;
  for (let i = 0; i < P.count; i++) { this.p.push(P.getX(i), P.getY(i), P.getZ(i)); this.n.push(N.getX(i), N.getY(i), N.getZ(i)); this.c.push(...col); this.uv.push(P.getZ(i) * 9, P.getY(i) * 9); }
  if (g.index) for (const k of g.index.array) this.i.push(base + k); else for (let i = 0; i < P.count; i++) this.i.push(base + i); g.dispose();
};
Soup.prototype.geometry = function () {
  const g = new THREE.BufferGeometry(), F = (a, n) => new THREE.Float32BufferAttribute(a, n);
  g.setAttribute("position", F(this.p, 3)); g.setAttribute("normal", F(this.n, 3)); g.setAttribute("color", F(this.c, 3)); g.setAttribute("uv", F(this.uv, 2)); g.setIndex(this.i); return g;
};
function createCabin(id, tilt, pivot, envMap, shape) {
  const o = CABINS[id], eye = carById(id).phys.eye, lin = h => { const c = new THREE.Color(h).convertSRGBToLinear(); return [c.r, c.g, c.b]; }, grey = v => [v, v, v * 1.06], bell = t => Math.exp(-t * t);
  // the higher the front wings stand over the bonnet, the lower the car has to sit to keep the road in view
  const drop = o.drop, low = Math.max(drop, shape.wingY - shape.cutY + (o.gap || 0.25)), reach = o.reach, foot = shape.foot, [ex, ey, ez] = eye;
  const root = new THREE.Group(), cluster = new THREE.Group(), fixed = new THREE.Group(); root.name = "cockpit"; root.add(cluster); tilt.add(root, fixed);
  const own = [], mesh = (parent, geo, mat, name) => { const m = new THREE.Mesh(geo, mat); m.name = name; m.frustumCulled = false; parent.add(m); own.push(m); return m; };
  const tex = cabinTexture(o.weave), std = rough => new THREE.MeshStandardMaterial({ vertexColors: true, map: tex, roughness: rough, metalness: 0, envMap, envMapIntensity: 0.35, side: THREE.DoubleSide });

  /* dash top: from the foot of the windscreen, over a soft crest, down towards the driver. Rows: [ahead, below the eye, shade] */
  const s = new Soup(), wide = o.wide || 0.15, a0 = reach + 0.07, zMax = foot + 0.07;
  const rows = [[a0 + 0.12, drop + 0.09, 0.5], [a0, drop + 0.012, 0.6], [reach - 0.08, drop + 0.004, 0.9], [reach - 0.18, drop + 0.012, 1.1], [reach - 0.235, drop + 0.026, 1.25], [reach - 0.27, drop + 0.055, 0.9], [reach - 0.285, drop + 0.11, 0.6], [reach - 0.27, drop + 0.2, 0.4], [reach - 0.25, drop + 0.5, 0.25]];
  const row = v => { const t = v * (rows.length - 1), i = Math.min(rows.length - 2, Math.floor(t)), f = t - i, m = f * f * (3 - 2 * f), A = rows[i], B = rows[i + 1]; return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * (i ? f : m), A[2] + (B[2] - A[2]) * f]; };
  const top = (u, v) => {
    const z = (u * 2 - 1) * zMax, r = row(v), side = Math.pow(Math.abs(u * 2 - 1), 4), near = Math.min(1, Math.max(0, (v - 0.15) / 0.3)) * Math.min(1, Math.max(0, (0.95 - v) / 0.25));
    const hood = o.hood * bell((z - ez) / wide) * near, mid = -0.018 * bell((z - (ez < -0.1 ? 0.06 : 9)) / 0.16) * near;
    return [ex + r[0] - side * 0.12 * (v < 0.2 ? 1 : 0.35), ey - r[1] + hood + mid - side * 0.01, z];
  };
  s.grid(56, 32, top, (u, v) => { const r = row(v), c = o.dash * r[2] * 1.5; return grey(c); });
  // thin accent line just under the crest
  const lip = lin(o.lip); s.grid(56, 1, (u, v) => { const p = top(u, 0.578 + v * 0.018), k = 0.0025; return [p[0] - k, p[1] + k, p[2]]; }, () => lip.map(q => q * 0.75));
  // door tops, running back past the driver
  for (const e of [1, -1]) s.grid(10, 6, (u, v) => { const a = -Math.PI / 2 + v * Math.PI, x = ex + reach + 0.05 - u * 1.3; return [x, ey - drop - 0.045 + 0.06 * Math.cos(a) - (v > 0.85 || v < 0.15 ? 0.3 : 0) - 0.01 * u - 0.05 * Math.max(0, 1 - u * 8), e * (foot + 0.07 + 0.12 * Math.sin(a))]; }, (u, v) => grey(o.dash * (0.7 + v)));
  // the screen stands in a small black housing
  const gx = ex + reach - 0.292, gy = ey - drop - 0.050 + o.hood * 0.6;
  mesh(root, s.geometry(), std(o.weave ? 0.42 : 0.86), "dash");

  /* steering wheel: turns about its own axis inside a tilted holder */
  const w = new Soup(), R = 0.172, dark = grey(0.018), spoke = lin(o.spoke), mark = lin(o.mark), column = new THREE.Group(), spin = new THREE.Group();
  const ring = (a, b, seg, tube, col, r) => { const g = new THREE.TorusGeometry(r || R, tube, 10, seg, b - a); g.rotateZ(a); g.rotateY(-Math.PI / 2); g.scale(1, 1, -1); w.add(g, col); };   // angle 0 = right, 90 = top, as the driver sees it
  const D = Math.PI / 180, bar = (len, h, th, x, y, z, turn, col) => { const g = new THREE.BoxGeometry(th, h, len); g.applyMatrix4(new THREE.Matrix4().makeRotationX(turn)); g.translate(x, y, z); w.add(g, col); };
  if (o.yoke) {                                                // racing yoke: two grips joined by a carbon plate with buttons
    for (const e of [1, -1]) { const g = new THREE.TorusGeometry(0.15, 0.019, 10, 16, 96 * D); g.rotateZ(-46 * D); g.rotateY(-Math.PI / 2); g.scale(1, 1, -e); w.add(g, dark); bar(0.075, 0.05, 0.02, 0.004, 0.072, e * 0.088, -e * 0.25, grey(0.03)); bar(0.075, 0.045, 0.02, 0.004, -0.07, e * 0.088, e * 0.25, grey(0.03)); }
    bar(0.212, 0.165, 0.024, 0, 0.012, 0, 0, grey(0.026)); bar(0.17, 0.007, 0.026, -0.003, 0.088, 0, 0, mark);
    [["#C8161D", -0.088, 0.062], ["#2E9E4A", 0.088, 0.062], ["#F6C500", -0.088, 0.022], ["#3FA9E0", 0.088, 0.022], ["#D8DBDF", -0.05, -0.022], ["#D8DBDF", 0.05, -0.022]].forEach(([c, z, y]) => { const g = new THREE.CylinderGeometry(0.009, 0.010, 0.012, 14); g.rotateZ(Math.PI / 2); g.translate(-0.016, y, z); w.add(g, lin(c)); });
  } else {
    ring(-52 * D, 84 * D, 34, 0.0165, dark); ring(96 * D, 232 * D, 34, 0.0165, dark); ring(84 * D, 96 * D, 4, 0.0172, mark); ring(232 * D, 308 * D, 10, 0.0165, dark, R * 0.985);
    for (const e of [1, -1]) { bar(0.115, 0.034, 0.012, 0.004, 0.004, e * 0.108, e * 0.10, spoke); bar(0.05, 0.026, 0.016, -0.006, 0.006, e * 0.085, e * 0.1, grey(0.012)); }
    bar(0.03, 0.12, 0.012, 0.004, -0.1, 0, 0, spoke);
    const hub = new THREE.CylinderGeometry(0.052, 0.058, 0.034, 28); hub.rotateZ(Math.PI / 2); w.add(hub, grey(0.02));
    const badge = new THREE.CylinderGeometry(0.016, 0.016, 0.006, 20); badge.rotateZ(Math.PI / 2); badge.translate(-0.019, 0, 0); w.add(badge, mark);
  }
  column.position.set(ex + reach - 0.40, ey - drop - (o.yoke ? -0.01 : 0.06), ez); column.rotation.z = -0.36; column.add(spin); cluster.add(column);
  mesh(spin, w.geometry(), std(0.7), "steering");

  /* small screen: gear, speed and a strip of revs, redrawn at most ten times a second */
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 80; const g2 = cv.getContext("2d"), st = new THREE.CanvasTexture(cv); st.encoding = THREE.sRGBEncoding; st.generateMipmaps = false; st.minFilter = THREE.LinearFilter;
  const sg = new THREE.PlaneGeometry(0.235, 0.0735); sg.rotateY(-Math.PI / 2); const screen = mesh(o.yoke ? spin : cluster, sg, new THREE.MeshBasicMaterial({ map: st, toneMapped: false }), "screen"); if (o.yoke) { screen.position.set(-0.016, 0.040, 0); screen.scale.set(1, 0.68, 0.62); } else { screen.position.set(gx - 0.008, gy, ez); screen.rotation.z = -0.32; }
  let since = 1, last = "";
  function draw(c) {
    const ui = window.__game && window.__game.settings, mph = ui && ui.units === "mph", v = Math.round(Math.abs(c.speed || 0) * (mph ? 2.23694 : 3.6)), n = Math.round(Math.min(1, c.rpm || 0) * 24), k = v + "|" + c.gear + "|" + n;
    if (k === last) return; last = k;
    g2.fillStyle = "#15171a"; g2.fillRect(0, 0, 256, 80); g2.fillStyle = "#05070a"; g2.fillRect(3, 3, 250, 74);
    for (let i = 0; i < 24; i++) { g2.fillStyle = i >= n ? "#1b2026" : i > 20 ? "#ff3b30" : i > 16 ? "#ffd23c" : o.face; g2.fillRect(8 + i * 10, 6, 8, 13); }
    g2.textBaseline = "alphabetic"; g2.fillStyle = "#ffffff"; g2.textAlign = "center"; g2.font = "800 58px system-ui,-apple-system,sans-serif"; g2.fillText(c.gear < 0 ? "R" : c.gear === 0 ? "N" : c.gear || 1, 128, 73);
    g2.font = "700 34px system-ui,-apple-system,sans-serif"; g2.textAlign = "right"; g2.fillText(v, 238, 58); g2.font = "600 14px system-ui,-apple-system,sans-serif"; g2.fillStyle = "#8b96a3"; g2.fillText(mph ? "mph" : "km/h", 238, 74);
    g2.textAlign = "left"; g2.fillText("lap", 18, 74); g2.font = "700 34px system-ui,-apple-system,sans-serif"; g2.fillStyle = o.face; g2.fillText(c.lap || 1, 18, 58);
    st.needsUpdate = true;
  }

  /* pillars and the edge of the roof, drawn to the frame: y and z are shares of the view, the group is scaled to match the camera */
  const f = new Soup(), far = 0.7, hw = T0 * 844 / 390, at = (nx, ny) => [far, ny * T0 * far, nx * hw * far];
  const strip = (path, w0, w1, col) => f.grid(path.length - 1 > 6 ? path.length - 1 : 12, 1, (u, v) => { const t = u * (path.length - 1), i = Math.min(path.length - 2, Math.floor(t)), k = t - i, a = path[i], b = path[i + 1], w2 = w0 + (w1 - w0) * u; return at(a[0] + (b[0] - a[0]) * k + (v - 0.5) * w2, a[1] + (b[1] - a[1]) * k); }, (u, v) => col(v));
  const arc = []; for (let i = 0; i <= 28; i++) { const u = i / 14 - 1; arc.push([u * 1.5, 0.90 - 0.045 * Math.pow(Math.abs(u) * 1.5, 3)]); }
  f.grid(28, 1, (u, v) => { const p = arc[Math.round(u * 28)] || arc[28]; return at(p[0], p[1] + v * 0.5); }, (u, v) => grey(v < 0.5 ? 0.022 : 0.008));
  strip([[-1.03, -0.62], [-0.955, 0.1], [-0.86, 1.0]], 0.05, 0.04, v => grey(v > 0.5 ? 0.03 : 0.010)); strip([[1.03, -0.62], [0.955, 0.1], [0.86, 1.0]], 0.05, 0.04, v => grey(v < 0.5 ? 0.03 : 0.010));
  const frame = mesh(fixed, f.geometry(), new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide }), "frame");
  let T = T0, aspect = 844 / 390; frame.onBeforeRender = (r, sc, cam) => { if (cam.isPerspectiveCamera) { T = Math.tan(cam.fov * Math.PI / 360); aspect = cam.aspect; } };   // used from the next frame on

  const cabin = {
    eye, reach, drop: low, sink: 0, place: null,
    show(on) { root.visible = fixed.visible = on; since = 1; },
    update(car, dt) {
      // a wider view shows more of what is near, so sit the car lower: dash and bonnet keep their share of the picture at any speed and on any screen
      const tall = Math.max(0, Math.min(1, (1.2 - aspect) / 0.7)); cabin.sink = 0.022 + 0.47 * (T - T0); if (cabin.place) cabin.place(cabin.sink + (o.tall || 0.20) * tall);
      root.position.y = -pivot - cabin.sink - 0.13 * tall; cluster.position.y = 0.012 + 0.085 * tall; fixed.position.set(ex, ey - pivot, ez); fixed.scale.set(1, T / T0, T * aspect / hw);
      const q = Math.min(1, Math.abs(car.wheelSteer) / 0.62); spin.rotation.x = Math.sign(car.wheelSteer) * Math.pow(q, 0.65) * 1.75;       // 100 degrees at full lock, livelier near the middle
      since += dt; if (since >= 0.1) { since = 0; draw(car); }
    },
    dispose() { for (const m of own) { m.geometry.dispose(); m.material.dispose(); } tex.dispose(); st.dispose(); tilt.remove(root, fixed); },
  };
  return cabin;
}

export function createCarModel(id, { lod = "hi", env } = {}) {
  const group = new THREE.Group(), body = new THREE.Group(), tilt = new THREE.Group(), PIVOT = 0.42;
  group.name = id; tilt.position.y = PIVOT; body.position.y = -PIVOT; tilt.add(body); group.add(tilt);
  const u = { uSpin: { value: 0 }, uSteer: { value: 0 }, uBrake: { value: 0 }, uCut: { value: new THREE.Vector4() } };
  const envMap = env === undefined ? outdoor() : env;
  let owned = [], driver = false, glowing = null, shape = null, cabin = null;
  const api = { group, length: 0, width: 0, eye: { x: 0, y: 1.1, z: 0 }, update, setLod, setDriverView, dispose };

  function mesh(parent, geo, mat, name) { if (!geo) return; const m = new THREE.Mesh(geo, mat); m.name = name; parent.add(m); owned.push(m); return m; }
  function clear() {
    for (const m of owned) { m.parent.remove(m); m.material.dispose(); if (m.name === "shadow") m.geometry.dispose(); if (m.userData.tex) m.userData.tex.dispose(); }
    owned = [];
  }
  function make(level) {
    clear();
    const v = parts(id, level), hi = level === "hi", Car3D = window.Car3D, pm = Car3D.material("paint", v.look);
    const ao = v.packed ? (hi ? 2 : 1) : 0;                                   // rivals skip the weave and the flakes
    const std = wheel => patch(new THREE.MeshStandardMaterial({ vertexColors: true, envMap, side: THREE.DoubleSide, envMapIntensity: 0.95 }), u, wheel, ao);
    if (v.paint) mesh(body, v.paint, patch(new THREE.MeshPhysicalMaterial({ vertexColors: true, envMap, clearcoat: pm.clearcoat, clearcoatRoughness: pm.clearcoatRoughness, envMapIntensity: pm.envMapIntensity }), u, false, ao), "paint");
    mesh(body, v.body, std(false), "body");
    mesh(group, v.wheels, std(true), "wheels");
    for (const geo of v.cover) mesh(body, geo, new THREE.MeshStandardMaterial({ color: new THREE.Color(0xdce8f0).convertSRGBToLinear(), envMap, roughness: 0.05, transparent: true, opacity: 0.16, depthWrite: false }), "cover");
    if (hi && v.glow) { const g = mesh(body, v.glow, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }), "glow"); g.visible = false; }
    const sh = groundShadow(v.L, v.W);
        group.add(sh); owned.push(sh);
    api.length = v.L; api.width = v.W;
    const e = carById(id).phys.eye; api.eye.x = e[0]; api.eye.y = e[1]; api.eye.z = e[2];
    glowing = owned.find(m => m.name === "glow") || null;
    lod = level; shape = v; if (driver) seat(); else u.uCut.value.x = 0;
  }
  function update(car, dt) {
    if (driver && cabin) cabin.update(car, dt || 0);
    group.position.set(car.x, 0, car.z); group.rotation.y = car.h;
    tilt.rotation.set(car.roll || 0, 0, car.pitch || 0); tilt.position.y = PIVOT + (car.bump || 0);
    u.uSpin.value = car.wheelSpin % (Math.PI * 2); u.uSteer.value = car.wheelSteer;                                                     // + steers right (towards +z)
    u.uBrake.value = car.brake > 0.05 ? 1 : 0; if (glowing) glowing.visible = u.uBrake.value > 0 && !driver;
  }
  function setLod(level) { if (level !== lod) { make(level); setDriverView(driver); } }
  // the body is slid back and down a little, so that bonnet and wings sit right for the fixed eye point; the cockpit is built round the eye
  function seat() {
    if (!cabin) cabin = createCabin(id, tilt, PIVOT, envMap, shape);
    const dx = cabin.eye[0] + cabin.reach - shape.wsX, dy = cabin.eye[1] - cabin.drop - shape.cutY;
    cabin.place = sink => { body.position.set(dx, dy - PIVOT - sink, 0); };
    cabin.place(cabin.sink); u.uCut.value.set(1, shape.wsX + 0.02, shape.foot + 0.045, cabin.eye[0] - dx + 0.1);
  }
  function setDriverView(on) {
    driver = !!on;
    if (driver) seat(); else { body.position.set(0, -PIVOT, 0); u.uCut.value.x = 0; }
    if (cabin) cabin.show(driver);
    for (const m of owned) if (m.name === "cover" || m.name === "wheels") m.visible = !driver;
    if (glowing) glowing.visible = false;
  }
  function dispose() { clear(); if (cabin) cabin.dispose(); cabin = null; }
  make(lod);
  return api;
}

/* ── showroom ── */
export function createShowroom() {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, 0.5, 200);
  const lin = h => new THREE.Color(h).convertSRGBToLinear();
  const tex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")); const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t; };
  scene.background = new THREE.Color("#0b0d10");   // the clear colour is not converted, so give it as seen
  const flat = (geo, o) => { const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial(Object.assign({ toneMapped: false }, o))); scene.add(m); return m; };
  // floor: a pool of light fading into the dark
  const floor = flat(new THREE.PlaneGeometry(40, 40), { map: tex(512, 512, g => {
    const r = g.createRadialGradient(256, 256, 0, 256, 256, 256);
    r.addColorStop(0, "#343940"); r.addColorStop(0.16, "#23272d"); r.addColorStop(0.42, "#121418"); r.addColorStop(1, "#0b0d10"); g.fillStyle = r; g.fillRect(0, 0, 512, 512);
  }) });
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.16;
  const disc = flat(new THREE.CylinderGeometry(3.05, 3.12, 0.15, 72), { color: lin("#101216") }); disc.position.y = -0.085;
  const top = flat(new THREE.CircleGeometry(3.0, 72), { map: tex(512, 512, g => {
    const r = g.createRadialGradient(256, 200, 20, 256, 256, 256); r.addColorStop(0, "#4a5058"); r.addColorStop(1, "#1b1e23"); g.fillStyle = r; g.fillRect(0, 0, 512, 512);
    g.strokeStyle = "rgba(255,255,255,0.07)"; g.lineWidth = 2; for (const q of [110, 180, 244]) { g.beginPath(); g.arc(256, 256, q, 0, 7); g.stroke(); }
  }) });
  top.rotation.x = -Math.PI / 2; top.position.y = -0.008;
  const ring = flat(new THREE.TorusGeometry(3.06, 0.022, 6, 96), { color: lin("#ffc86a") }); ring.rotation.x = -Math.PI / 2; ring.position.y = -0.012;
  // soft light strips behind the car
  const glow = tex(64, 256, g => { const r = g.createLinearGradient(0, 0, 0, 256); r.addColorStop(0, "rgba(190,215,255,0)"); r.addColorStop(0.5, "rgba(190,215,255,1)"); r.addColorStop(1, "rgba(190,215,255,0)"); g.fillStyle = r; g.fillRect(12, 0, 40, 256); });
  const strips = new THREE.Group(); scene.add(strips);
  for (let i = -4; i <= 4; i++) { const m = flat(new THREE.PlaneGeometry(0.22, 7), { map: glow, transparent: true, depthWrite: false, opacity: 0.16 - Math.abs(i) * 0.022 }); strips.add(m); m.position.set(i * 2.4, 2.6, -11 + Math.abs(i) * 0.5); }
  const key = new THREE.DirectionalLight(0xfff1de, 0.6); key.position.set(3, 7, 4);
  const rim = new THREE.DirectionalLight(0xcfe0ff, 0.7); rim.position.set(-4, 3, -5);
  scene.add(key, rim);

  const holder = new THREE.Group(); scene.add(holder);
  let model = null, current = null, yaw = -0.62, lastAspect = 0;
  function setCar(id) {
    if (id === current || !RECORDS[id]) return;
    if (model) { holder.remove(model.group); model.dispose(); }
    current = id; model = createCarModel(id, { lod: "hi", env: null }); holder.add(model.group); lastAspect = 0;
  }
  // portrait: car in the upper part, menu below. landscape: car on the left, menu on the right 45%.
  function frame(aspect) {
    const portrait = aspect < 1, t = Math.tan(camera.fov * Math.PI / 360), len = (model ? model.length : 4.6) + 0.45;
    const fw = portrait ? 0.9 : 0.5, fh = portrait ? 0.3 : 0.6;
    const dist = Math.max(len / (2 * t * aspect * fw), 2.1 / (2 * t * fh));
    const el = 0.2; camera.position.set(0, 0.55 + Math.sin(el) * dist, Math.cos(el) * dist); camera.lookAt(0, 0.55, 0);
    camera.aspect = aspect;
    camera.setViewOffset(aspect * 1000, 1000, portrait ? 0 : aspect * 1000 * 0.225, portrait ? 210 : 30, aspect * 1000, 1000);
    strips.position.z = 0;
  }
  return {
    scene, camera, setCar,
    update(dt, aspect) { if (aspect !== lastAspect) frame(lastAspect = aspect); yaw += dt * 0.28; holder.rotation.y = yaw; },
    environment(renderer) { return scene.environment || (scene.environment = window.Car3D.environment(renderer)); },
  };
}
