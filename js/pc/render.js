// The PC picture. The scene is drawn exactly as on the phone, but into a buffer with depth, and then finished in full-screen passes:
//   sun shadows (one map for the scenery, a finer one for the cars) and contact shading → light → glow and sun shafts → motion blur and grading.
// Needs WebGL 2 with half-float buffers; createPicture() returns null without them and the game keeps the plain picture.
import { DAY } from "../scenery-kit.js";
import { dressTrack, asphalt, createReflections } from "./look.js";
import { FIELD as CARS } from "../race.js";                     // the most cars it can light: a full grid
const THREE = window.THREE;

const VERT = "varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }";
const LINEAR = "vec3 lin(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); } vec3 srgb(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }";
const NOISE = "float noise(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }";      // interleaved gradient noise: even grain, no clumps
const WORLD = `uniform sampler2D tDepth; uniform mat4 unproject;
  vec3 worldAt(vec2 uv, float d) { vec4 p = unproject * vec4(vec3(uv, d) * 2.0 - 1.0, 1.0); return p.xyz / p.w; }`;

const SHADE = `
  ${LINEAR} ${NOISE} ${WORLD}
  uniform sampler2D tScene, tFar, tNear, tAo, tRoad; uniform mat4 farM, nearM, boxes[${CARS}]; uniform vec3 eye, sun, shade, sky, glare; uniform vec4 sizes[${CARS}]; uniform vec2 px; uniform float farTexel, reach, inside, backlit;
  varying vec2 vUv;
  const vec2 DISC[8] = vec2[8](vec2(-0.33, 0.12), vec2(0.42, -0.31), vec2(-0.71, -0.45), vec2(0.18, 0.62), vec2(0.86, 0.29), vec2(-0.56, 0.78), vec2(-0.09, -0.88), vec2(0.62, 0.74));
  float lit(sampler2D map, mat4 m, vec3 p, float soft, float bias, float turn, bool smoothly) {
    vec3 q = (m * vec4(p, 1.0)).xyz * 0.5 + 0.5; vec2 e = min(q.xy, 1.0 - q.xy); float edge = smoothstep(0.0, 0.04, min(e.x, e.y));
    if (edge <= 0.0) return 1.0;
    float s = 0.0, a = sin(turn), b = cos(turn); mat2 r = mat2(b, a, -a, b);
    if (smoothly) {                                                                       // on paint: 4 x 4 readings weighted by distance, because grain or the map's own squares would show
      vec2 size = vec2(textureSize(map, 0)), c = q.xy * size - 0.5, f = fract(c); c = floor(c) + 0.5;
      for (int i = 0; i < 16; i++) { vec2 o = vec2(i % 4 - 1, i / 4 - 1), w = 1.0 - abs(o - f) * 0.5; s += w.x * w.y * smoothstep(-bias * 1.6, -bias * 0.5, texture2D(map, (c + o) / size).r - q.z); }
      return mix(1.0, s / 4.0, edge);
    }
    for (int i = 0; i < 8; i++) s += step(q.z - bias, texture2D(map, q.xy + r * DISC[i] * soft).r);
    return mix(1.0, s / 8.0, edge);
  }
  void main() {
    vec4 drawn = texture2D(tScene, vUv); vec3 col = lin(max(drawn.rgb, 0.0)); float d = texture2D(tDepth, vUv).r;
    if (d >= 0.99999) { gl_FragColor = vec4(col, 0.0); return; }
    vec3 p = worldAt(vUv, d); float dist = distance(p, eye);
    // which car is this? 0 = scenery. The motion blur uses it to keep cars sharp that move along with us.
    float id = 0.0;
    for (int i = 0; i < ${CARS}; i++) { vec3 q = (boxes[i] * vec4(p, 1.0)).xyz; if (sizes[i].w > 0.0 && abs(q.x) < sizes[i].x && abs(q.z) < sizes[i].z && q.y > 0.045 && q.y < sizes[i].y) id = float(i + 1); }
    if (inside > 0.0 && dist < 2.1 && p.y > 0.3) id = inside;                           // the cockpit round the driver
    // facing, from the neighbours: take the flatter side of each pair so outlines stay clean
    float dl = texture2D(tDepth, vUv - vec2(px.x, 0.0)).r, dr = texture2D(tDepth, vUv + vec2(px.x, 0.0)).r, dn = texture2D(tDepth, vUv - vec2(0.0, px.y)).r, du = texture2D(tDepth, vUv + vec2(0.0, px.y)).r;
    vec3 ax = abs(dl - d) < abs(dr - d) ? p - worldAt(vUv - vec2(px.x, 0.0), dl) : worldAt(vUv + vec2(px.x, 0.0), dr) - p;
    vec3 ay = abs(dn - d) < abs(du - d) ? p - worldAt(vUv - vec2(0.0, px.y), dn) : worldAt(vUv + vec2(0.0, px.y), du) - p;
    vec3 n = normalize(cross(ax, ay)); float facing = id > 0.0 ? (drawn.a < 0.52 ? drawn.a * 2.0 : smoothstep(0.18, 0.55, dot(n, sun))) : smoothstep(0.02, 0.3, dot(n, sun));
    float turn = noise(gl_FragCoord.xy) * 6.283, away = 1.0 - smoothstep(reach * 0.72, reach, dist);
    float low = 1.0 - smoothstep(3.5, 9.0, p.y);                                       // the leaves have their light painted in: only what is near the ground takes shadow
    vec3 lifted = id > 0.0 ? p + sun * 0.05 : p + n * (0.02 + dist * 0.0008);            // on cars n is too noisy close up
    float s = min(lit(tFar, farM, lifted, farTexel * (id > 0.0 ? 2.0 : 3.2), 0.0016, turn, id > 0.0), lit(tNear, nearM, lifted, 0.0011, id > 0.0 ? 0.0012 : 0.0004, turn, id > 0.0));
    float dark = (1.0 - s) * facing * low * away;
    // asphalt: grey ground takes a faint sheen from the sky at a flat angle, and glitters towards a low sun
    float hi = max(col.r, max(col.g, col.b)), grey = 1.0 - smoothstep(0.10, 0.22, (hi - min(col.r, min(col.g, col.b))) / max(hi, 0.01));
    float road = id > 0.0 ? 0.0 : grey * (1.0 - smoothstep(0.03, 0.06, abs(p.y))) * (1.0 - smoothstep(0.16, 0.34, hi)) * (1.0 - smoothstep(120.0, 260.0, dist));
    if (road > 0.0) { vec3 e = normalize(eye - p), hv = normalize(e + sun); float f = pow(1.0 - max(e.y, 0.0), 5.0);
      float stones = textureGrad(tRoad, p.xz / 2.6, dFdx(p.xz) / 2.6 * 0.7, dFdy(p.xz) / 2.6 * 0.7).r - 0.44, worn = textureLod(tRoad, p.xz / 71.0, 5.0).r + textureLod(tRoad, p.zx / 23.0, 5.5).r - 0.88, near = 1.0 - smoothstep(10.0, 45.0, dist), g = clamp(stones * 2.0 + 0.5, 0.0, 1.0);
      col *= 1.0 + road * (stones * 1.25 + worn * 1.5);
      col += road * (sky * f * 0.10 + glare * pow(max(hv.y, 0.0), 90.0) * (0.75 + 0.5 * g * near) * (1.0 - dark)); }
    // turf: tufts, and drier and lusher patches
    float turf = id > 0.0 ? 0.0 : (1.0 - smoothstep(0.05, 0.12, abs(p.y))) * smoothstep(0.84, 0.95, col.g / max(col.r, 1e-3)) * (1.0 - smoothstep(3.2, 4.5, col.g / max(col.r, 1e-3))) * smoothstep(1.7, 2.3, col.g / max(col.b, 1e-3)) * (1.0 - smoothstep(120.0, 220.0, dist));
    if (turf > 0.0) {
      float tuft = textureGrad(tRoad, p.xz / 4.6, dFdx(p.xz) / 4.6 * 0.7, dFdy(p.xz) / 4.6 * 0.7).r + textureGrad(tRoad, p.zx / 1.7, dFdx(p.zx) / 1.7, dFdy(p.zx) / 1.7).r - 0.88, patch1 = textureLod(tRoad, p.xz / 90.0, 4.5).r + textureLod(tRoad, p.zx / 31.0, 5.0).r - 0.88;
      col *= mix(vec3(1.0), (1.0 + tuft * 1.3) * (vec3(1.0) + patch1 * vec3(3.4, 1.8, 1.0)), turf);
    }
    // looking towards the sun we see the shaded side of things, with the sun behind us the lit side
    float toward = dot(normalize(p.xz - eye.xz), normalize(sun.xz)) * smoothstep(0.8, 3.0, p.y) * (id > 0.0 ? 0.0 : 1.0) * backlit;
    col *= mix(vec3(1.0), toward > 0.0 ? vec3(0.62, 0.60, 0.62) : vec3(1.14, 1.10, 1.02), abs(toward) * abs(toward));
    col *= mix(vec3(1.0), shade, dark);
    col *= mix(1.0, texture2D(tAo, vUv).r, 1.0 - smoothstep(60.0, 110.0, dist));
    gl_FragColor = vec4(col, id / 8.0);
  }`;

const AO = `
  ${NOISE} ${WORLD}
  uniform mat4 project; uniform vec3 eye; uniform vec2 px; varying vec2 vUv;
  void main() {
    float d = texture2D(tDepth, vUv).r; if (d >= 0.99999) { gl_FragColor = vec4(1.0); return; }
    vec3 p = worldAt(vUv, d), n = normalize(cross(dFdx(p), dFdy(p))); float dist = distance(p, eye); if (dist > 110.0) { gl_FragColor = vec4(1.0); return; }
    float r = 0.55 + dist * 0.012, turn = noise(gl_FragCoord.xy) * 6.283, sum = 0.0;
    vec3 t = normalize(abs(n.y) < 0.9 ? cross(n, vec3(0.0, 1.0, 0.0)) : cross(n, vec3(1.0, 0.0, 0.0))), b = cross(n, t);
    for (int i = 0; i < 12; i++) {
      float f = (float(i) + 0.5) / 12.0, a = turn + float(i) * 2.39996, h = sqrt(1.0 - f * 0.92);
      vec3 q = p + n * 0.02 + (t * cos(a) * h + b * sin(a) * h + n * (0.12 + f * 0.8)) * r * (0.2 + 0.8 * fract(f * 5.3 + 0.37));
      vec4 c = project * vec4(q, 1.0); vec2 uv = c.xy / c.w * 0.5 + 0.5; if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) continue;
      float there = distance(worldAt(uv, texture2D(tDepth, uv).r), eye), here = distance(q, eye);
      sum += step(there, here - 0.02) * smoothstep(1.0, 0.0, (here - there) / (r * 2.2));
    }
    gl_FragColor = vec4(vec3(1.0 - sum / 12.0 * 1.05), 1.0);
  }`;
const AO_BLUR = `
  uniform sampler2D tIn, tDepth; uniform vec2 px; uniform float near; varying vec2 vUv;
  float z(vec2 uv) { return near / max(1.0 - texture2D(tDepth, uv).r, 1e-6); }
  void main() { float c = z(vUv), s = 0.0, w = 0.0; for (int y = -2; y <= 1; y++) for (int x = -2; x <= 1; x++) { vec2 uv = vUv + (vec2(x, y) + 0.5) * px; float k = step(abs(z(uv) - c), 0.25 + c * 0.03) + 0.001; s += texture2D(tIn, uv).r * k; w += k; } gl_FragColor = vec4(vec3(s / w), 1.0); }`;

const BRIGHT = "uniform sampler2D tIn; varying vec2 vUv; void main() { vec3 c = min(texture2D(tIn, vUv).rgb, 6.0); float l = mix(max(c.r, max(c.g, c.b)), dot(c, vec3(0.3, 0.6, 0.1)), 0.65); gl_FragColor = vec4(c * smoothstep(0.82, 1.35, l), 1.0); }";
const DOWN = `uniform sampler2D tIn; uniform vec2 px; varying vec2 vUv;
  void main() { vec3 s = texture2D(tIn, vUv).rgb * 4.0; for (int i = 0; i < 4; i++) s += texture2D(tIn, vUv + px * vec2(i < 2 ? -1.0 : 1.0, i % 2 == 0 ? -1.0 : 1.0)).rgb; gl_FragColor = vec4(s / 8.0, 1.0); }`;
const UP = `uniform sampler2D tIn, tAdd; uniform vec2 px; varying vec2 vUv;
  void main() { vec3 s = vec3(0.0); for (int i = 0; i < 4; i++) { vec2 o = vec2(i < 2 ? -1.0 : 1.0, i % 2 == 0 ? -1.0 : 1.0); s += texture2D(tIn, vUv + px * o).rgb * 2.0 + texture2D(tIn, vUv + px * 2.0 * (i < 2 ? vec2(o.y, 0.0) : vec2(0.0, o.y))).rgb; } gl_FragColor = vec4(s / 12.0 + texture2D(tAdd, vUv).rgb, 1.0); }`;
// light between the trees: march from each pixel towards the sun and count how much open sky lies on the way
const SHAFTS = `${NOISE} uniform sampler2D tDepth, tIn; uniform vec2 at; uniform float aspect; varying vec2 vUv;
  void main() { vec2 step1 = (at - vUv) / 28.0 * 0.86, uv = vUv + step1 * noise(gl_FragCoord.xy); float s = 0.0, k = 1.0;
    for (int i = 0; i < 28; i++) { vec2 q = (uv - at) * vec2(aspect, 1.0); s += step(0.99999, texture2D(tDepth, clamp(uv, 0.0, 1.0)).r) * exp(-dot(q, q) * 7.0) * k; k *= 0.965; uv += step1; }
    gl_FragColor = vec4(vec3(s / 18.0), 1.0); }`;

const FINAL = `
  ${LINEAR} ${NOISE} ${WORLD}
  uniform sampler2D tLit, tGlow, tShafts, tMirror; uniform mat4 before, moved[${CARS}]; uniform vec3 beam; uniform vec4 mirror; uniform vec2 size; uniform float blur, time, warm;
  varying vec2 vUv;
  void main() {
    vec4 c = texture2D(tLit, vUv); float d = texture2D(tDepth, vUv).r;
    // where was this point one frame ago? Streak along the difference, taking only samples of the same thing.
    vec4 p = vec4(worldAt(vUv, d), 1.0); int id = int(c.a * 8.0 + 0.5);
    for (int i = 0; i < ${CARS}; i++) if (id == i + 1) p = moved[i] * p;
    vec4 q = before * p; vec2 v = q.w > 0.0 ? (vUv - (q.xy / q.w * 0.5 + 0.5)) * blur : vec2(0.0); float len = length(v * size);
    v *= min(1.0, size.y * 0.045 / max(len, 1e-3));
    if (len > 0.7) {
      vec3 s = c.rgb; float w = 1.0, j = noise(gl_FragCoord.xy + 5.588 * mod(time * 60.0, 64.0)) - 0.5;
      for (int i = 0; i < 12; i++) { vec2 uv = vUv + v * ((float(i) + 0.5 + j) / 12.0 - 0.5); vec4 t = texture2D(tLit, uv); float k = 1.0 - step(0.06, abs(t.a - c.a)); s += t.rgb * k; w += k; }
      c.rgb = s / w;
    }
    vec3 col = c.rgb + texture2D(tGlow, vUv).rgb * 0.13 + texture2D(tShafts, vUv).r * beam;
    vec2 m = (vUv - mirror.xy) / mirror.zw;
    if (mirror.z > 0.0) {                                                                 // driver's view: the mirror
      vec2 e = abs(m - 0.5) * 2.0, r = max(e * vec2(mirror.z * size.x, mirror.w * size.y) * 0.5 - vec2(mirror.z * size.x, mirror.w * size.y) * 0.5 + mirror.w * size.y * 0.3, 0.0); float o = length(r) - mirror.w * size.y * 0.3, b = size.y * 0.007;
      if (max(e.x, e.y) < 1.2) { col = mix(col, vec3(0.006), 1.0 - smoothstep(b - 1.0, b, o)); col = mix(col, lin(texture2D(tMirror, vec2(1.0 - m.x, m.y)).rgb) * 0.88, 1.0 - smoothstep(-1.0, 0.0, o)); }
    }
    col = srgb(clamp(col, 0.0, 1.0));
    col = mix(col, col * col * (3.0 - 2.0 * col), 0.22);                                   // a little contrast
    float l = dot(col, vec3(0.3, 0.6, 0.1)); col = mix(vec3(l), col, 1.06) + (l - 0.5) * vec3(0.022, 0.004, -0.028) * warm;
    vec2 k = vUv - 0.5; col *= 1.0 - dot(k, k) * 0.34;
    gl_FragColor = vec4(col + (noise(gl_FragCoord.xy) - 0.5) / 255.0, 1.0);
  }`;

export function createPicture(renderer) {
  const gl = renderer.getContext();
  if (!renderer.capabilities.isWebGL2 || !gl.getExtension("EXT_color_buffer_float")) return null;
  const half = THREE.HalfFloatType, target = (w, h, o) => new THREE.WebGLRenderTarget(w, h, Object.assign({ type: half, depthBuffer: false, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter }, o));
  // drawn like the screen itself: same tone mapping and encoding as the phone, but brighter than white is kept
  const asScreen = t => { t.isXRRenderTarget = true; t.texture.encoding = THREE.sRGBEncoding; t.texture.internalFormat = "RGBA16F"; return t; };
  const depthOf = (w, h) => { const d = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; return d; };
  const shadowMap = n => { const t = new THREE.WebGLRenderTarget(n, n, { depthBuffer: true, magFilter: THREE.NearestFilter, minFilter: THREE.NearestFilter }); t.depthTexture = depthOf(n, n); return t; };

  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), stage = new THREE.Scene(); quad.frustumCulled = false; stage.add(quad);
  const pass = (fragmentShader, uniforms) => { const u = {}; for (const k in uniforms) u[k] = { value: uniforms[k] }; return new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false }); };
  const run = (mat, to) => { quad.material = mat; renderer.setRenderTarget(to); renderer.render(stage, flat); };
  const mats = n => Array.from({ length: n }, () => new THREE.Matrix4()), V2 = () => new THREE.Vector2(), V3 = () => new THREE.Vector3(), M4 = () => new THREE.Matrix4();

  const FAR = 2048, NEAR = 2048, farMap = shadowMap(FAR), nearMap = shadowMap(NEAR), SPAN = 320, CLOSE = 70;
  const farCam = new THREE.OrthographicCamera(-SPAN / 2, SPAN / 2, SPAN / 2, -SPAN / 2, 1, 700), nearCam = new THREE.OrthographicCamera(-CLOSE / 2, CLOSE / 2, CLOSE / 2, -CLOSE / 2, 1, 200);
  const unproject = M4(), project = M4(), before = M4(), boxes = mats(CARS), moved = mats(CARS), was = mats(CARS), sizes = Array.from({ length: CARS }, () => new THREE.Vector4()), sun = V3(), eye = V3();
  const shade = pass(SHADE, { tScene: null, tDepth: null, tFar: farMap.depthTexture, tNear: nearMap.depthTexture, tAo: null, farM: M4(), nearM: M4(), unproject, boxes, sizes, eye, sun, shade: V3(), sky: V3(), glare: V3(), px: V2(), farTexel: 1 / FAR, reach: 210, inside: 0, backlit: 1, tRoad: asphalt() });
  const ao = pass(AO, { tDepth: null, unproject, project, eye, px: V2() }), aoBlur = pass(AO_BLUR, { tIn: null, tDepth: null, px: V2(), near: 0.1 });
  const bright = pass(BRIGHT, { tIn: null }), down = pass(DOWN, { tIn: null, px: V2() }), up = pass(UP, { tIn: null, tAdd: null, px: V2() });
  const shafts = pass(SHAFTS, { tDepth: null, tIn: null, at: V2(), aspect: 1 });
  const final = pass(FINAL, { tLit: null, tGlow: null, tShafts: null, tMirror: null, tDepth: null, unproject, before, moved, beam: V3(), mirror: new THREE.Vector4(), size: V2(), blur: 0.5, time: 0, warm: 1 });
  const white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true;
  const black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); black.needsUpdate = true;

  const shine = createReflections(renderer);
  let W = 0, H = 0, T = {}, known = false, drawnAt = null, shadowOf = null, clock = 0;
  const pic = { level: 3, render, dispose, adopt: shine.adopt, dress: dressTrack, forget() { known = false; }, refresh() { drawnAt = null; } };      // level: 3 all, 2 without contact shading and shafts, 1 also fewer edge samples

  function size() {
    const s = renderer.getDrawingBufferSize(V2()); if (s.x === W && s.y === H && T.level === pic.level) return;
    for (const k in T) T[k]?.dispose?.(); for (const t of T.chain || []) t.dispose(); for (const t of T.rise || []) t.dispose();
    W = s.x; H = s.y; const w2 = Math.ceil(W / 2), h2 = Math.ceil(H / 2);
    T = { level: pic.level, scene: asScreen(target(W, H, { depthBuffer: true, samples: pic.level > 1 ? 4 : 2 })), lit: target(W, H), ao: target(w2, h2), ao2: target(w2, h2), shafts: target(Math.ceil(W / 4), Math.ceil(H / 4)), mirror: null, chain: [], rise: [] };
    T.scene.depthTexture = depthOf(W, H);
    for (let i = 1; i <= 6; i++) { const w = Math.max(2, W >> i), h = Math.max(2, H >> i); T.chain.push(target(w, h)); T.rise.push(target(w, h)); }
  }
  const hide = (list, fn) => { const off = list.filter(o => o && o.visible); off.forEach(o => { o.visible = false; }); fn(); off.forEach(o => { o.visible = true; }); };
  function aim(cam, x, z, span, map) {                                                     // look along the sun at a spot, in whole texels so edges do not crawl
    const t = span / map; cam.up.set(0, 1, 0); cam.position.copy(sun).multiplyScalar(cam.far * 0.5); cam.lookAt(0, 0, 0); cam.updateMatrixWorld();
    const p = V3().set(x, 0, z).applyQuaternion(cam.quaternion.clone().invert()); p.x = Math.round(p.x / t) * t; p.y = Math.round(p.y / t) * t; p.z += cam.far * 0.5;
    cam.position.copy(p.applyQuaternion(cam.quaternion)); cam.updateMatrixWorld();
    return M4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }

  // o: scenery, models, cars, player (index), driver (inside view), dt
  function render(scene, camera, o) {
    size(); clock += o.dt || 0; const auto = renderer.info.autoReset; renderer.info.autoReset = false; renderer.info.reset();
    camera.updateMatrixWorld(); eye.copy(camera.position); sun.set(...DAY.sun).normalize();
    project.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); unproject.copy(project).invert();
    const full = pic.level > 2, S = shade.uniforms, tone = renderer.toneMapping, parts = o.scenery.group.children, me = o.models[o.player];
    const blobs = o.models.map(m => m.group.getObjectByName("shadow"));

    /* shadow maps */
    const fwd = V3().set(0, 0, -1).applyQuaternion(camera.quaternion); fwd.y = 0; fwd.normalize();
    const fx = eye.x + fwd.x * SPAN * 0.36, fz = eye.z + fwd.z * SPAN * 0.36;
    if (!drawnAt || shadowOf !== o.scenery || Math.hypot(fx - drawnAt.x, fz - drawnAt.z) > 14) {      // the scenery stands still: only when we have moved on
      drawnAt = { x: fx, z: fz }; shadowOf = o.scenery; shade.uniforms.farM.value = aim(farCam, fx, fz, SPAN, FAR);
      const seen = parts.map(p => p.visible); parts.forEach(p => { if (p.isGroup) p.visible = true; });
      const skip = []; o.scenery.group.traverse(m => { if (m.isMesh && (["ribbon", "floor", "ground", "sky", "rubber"].includes(m.name) || m.material.isShaderMaterial)) skip.push(m); });
      hide([...skip, ...scene.children.filter(c => c !== o.scenery.group)], () => { renderer.setRenderTarget(farMap); renderer.clear(); renderer.render(scene, farCam); });
      parts.forEach((p, i) => { p.visible = seen[i]; });
    }
    const c = o.cars[o.player]; shade.uniforms.nearM.value = aim(nearCam, c.x + fwd.x * CLOSE * 0.3, c.z + fwd.z * CLOSE * 0.3, CLOSE, NEAR);
    const things = new Set(o.models.map(m => m.group)), glow = []; o.models.forEach(m => m.group.traverse(q => { if (q.name === "glow" || q.name === "cover" || q.name === "window") glow.push(q); }));
    if (o.driver) me.setDriverView(false);                                                 // the cockpit model is cut open: its shadow must be the whole car's
    hide([...blobs, ...glow, ...scene.children.filter(q => !things.has(q))], () => { renderer.setRenderTarget(nearMap); renderer.clear(); renderer.render(scene, nearCam); });
    if (o.driver) me.setDriverView(true); S.inside.value = o.driver ? o.player + 1 : 0;

    /* what the paint mirrors */
    if (o.scenery.sky.material.uniforms?.time) o.scenery.sky.material.uniforms.time.value = clock;
    shine.toSun.value.copy(sun); shine.strength.value = full && !o.driver ? 1 : 0;
    if (full && !o.driver) shine.draw(scene, me, o.scenery, !known);

    /* where every car is, and how it got there since the last picture */
    for (let i = 0; i < CARS; i++) {
      const m = o.models[i]; if (!m) { sizes[i].w = 0; continue; }
      m.group.updateMatrixWorld(); boxes[i].copy(m.group.matrixWorld).invert(); sizes[i].set(m.length / 2 + 0.12, 1.7, m.width / 2 + 0.2, 1);
      if (known) moved[i].multiplyMatrices(was[i], boxes[i]); else moved[i].identity(); was[i].copy(m.group.matrixWorld);
    }

    /* the mirror, from the driver's view only */
    const M = final.uniforms.mirror.value; M.set(0, 0, 0, 0);
    if (o.driver && W > H) {
      T.mirror ||= asScreen(target(768, 192, { depthBuffer: true, samples: 4 }));
      const back = o.mirrorCam ||= pic.back ||= new THREE.PerspectiveCamera(15, 4, 0.3, 2500), h = c.h; back.position.set(c.x - Math.cos(h) * 1.6, 1.22, c.z + Math.sin(h) * 1.6); back.up.set(0, 1, 0);
      back.lookAt(c.x - Math.cos(h) * 40, 0.6, c.z + Math.sin(h) * 40); o.scenery.sky.position.copy(back.position);
      hide([me.group], () => { renderer.setRenderTarget(T.mirror); renderer.render(scene, back); }); o.scenery.sky.position.copy(camera.position);
      const w = 0.27, hgt = w * W / H / 4; M.set(0.5 - w / 2, 1 - 0.022 - hgt, w, hgt); final.uniforms.tMirror.value = T.mirror.texture;
    }

    /* the picture itself */
    if (!before.known) before.known = true; if (!known) before.copy(project);
    hide(blobs.filter((b, i) => i === o.player || Math.hypot(o.cars[i].x - c.x, o.cars[i].z - c.z) < 30), () => { shine.mark.value = 1; renderer.setRenderTarget(T.scene); renderer.render(scene, camera); shine.mark.value = 0; });
    renderer.toneMapping = THREE.NoToneMapping; const depth = T.scene.depthTexture;
    if (full) {
      ao.uniforms.tDepth.value = depth; ao.uniforms.px.value.set(2 / W, 2 / H); run(ao, T.ao);
      aoBlur.uniforms.tIn.value = T.ao.texture; aoBlur.uniforms.tDepth.value = depth; aoBlur.uniforms.near.value = camera.near; aoBlur.uniforms.px.value.set(2 / W, 2 / H); run(aoBlur, T.ao2);
    }
    const low = DAY.sun[1] < 0.6; S.tScene.value = T.scene.texture; S.tDepth.value = depth; S.tAo.value = full ? T.ao2.texture : white; S.px.value.set(1 / W, 1 / H);
    S.shade.value.set(...(low ? [0.36, 0.42, 0.56] : [0.34, 0.40, 0.52])); S.backlit.value = low ? 1 : 0.35; S.sky.value.set(...(low ? [0.95, 0.80, 0.62] : [0.62, 0.78, 1.0])); S.glare.value.set(...(low ? [0.62, 0.44, 0.24] : [0.22, 0.21, 0.19])); run(shade, T.lit);
    bright.uniforms.tIn.value = T.lit.texture; run(bright, T.chain[0]);
    for (let i = 1; i < T.chain.length; i++) { const f = T.chain[i - 1]; down.uniforms.tIn.value = f.texture; down.uniforms.px.value.set(1 / f.width, 1 / f.height); run(down, T.chain[i]); }
    let from = T.chain[T.chain.length - 1]; for (let i = T.chain.length - 2; i >= 0; i--) { up.uniforms.tIn.value = from.texture; up.uniforms.tAdd.value = T.chain[i].texture; up.uniforms.px.value.set(0.5 / from.width, 0.5 / from.height); run(up, T.rise[i]); from = T.rise[i]; }

    const F = final.uniforms, s = V3().copy(sun).multiplyScalar(1000).add(eye).project(camera), ahead = fwd.dot(V3().set(sun.x, 0, sun.z).normalize());
    let beam = full && ahead > 0 && low ? ahead * (1 - Math.min(1, Math.max(0, Math.max(Math.abs(s.x), Math.abs(s.y)) - 1) / 0.9)) : 0;
    if (beam > 0.01) { shafts.uniforms.tDepth.value = depth; shafts.uniforms.at.value.set(s.x * 0.5 + 0.5, s.y * 0.5 + 0.5); shafts.uniforms.aspect.value = W / H; run(shafts, T.shafts); }
    F.beam.value.set(1, 0.78, 0.46).multiplyScalar(0.42 * Math.max(0, beam)); F.tShafts.value = beam > 0.01 ? T.shafts.texture : black;
    F.tLit.value = T.lit.texture; F.tGlow.value = from.texture; F.tDepth.value = depth; F.size.value.set(W, H); F.time.value = clock; F.warm.value = low ? 1 : 0.3;
    F.blur.value = o.still || !known ? 0 : 0.6 * Math.min(2, (1 / 60) / Math.max(o.dt || 1 / 60, 1 / 240)) ;
    run(final, null);
    before.copy(project); known = true; renderer.toneMapping = tone; renderer.info.autoReset = auto;
  }
  function dispose() { shine.dispose(); for (const k in T) T[k]?.dispose?.(); for (const t of [...(T.chain || []), ...(T.rise || []), farMap, nearMap]) t.dispose(); T = {}; W = H = 0; }
  return pic;
}
