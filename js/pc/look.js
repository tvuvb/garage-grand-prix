// What the PC version adds to the scene itself: a sky with real cloud shapes, a worn racing line, an asphalt texture and paint that mirrors its surroundings.
import { DAY, rng, canvas } from "../scenery-kit.js";
import { racingLine, speedProfile } from "../ai.js";
import { CARS } from "../cars.js";
const THREE = window.THREE;

/* ── sky ── */
function cloudSky(low) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { sun: { value: new THREE.Vector3(...DAY.sun).normalize() }, haze: { value: new THREE.Color(DAY.haze) }, time: { value: 0 }, low: { value: low ? 1 : 0 } },
    vertexShader: "varying vec3 vDir; void main() { vDir = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `uniform vec3 sun, haze; uniform float time, low; varying vec3 vDir;
      float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
      float fbm(vec2 p, int n) { float s = 0.0, a = 0.5; for (int i = 0; i < 6; i++) { if (i >= n) break; s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= 0.5; } return s; }
      float cover(vec2 w, int n) { float big = fbm(w * 0.55 + 3.1, 3); return smoothstep(0.0, 0.30, fbm(w * 1.7, n) + (big - 0.5) * 0.9 - mix(0.55, 0.50, low)); }
      void main() {
        vec3 d = normalize(vDir); float h = max(d.y, 0.0), s = max(dot(d, sun), 0.0);
        vec3 c = mix(haze, mix(vec3(0.60, 0.76, 0.92), vec3(0.68, 0.76, 0.87), low), smoothstep(0.0, 0.17, h));
        c = mix(c, mix(vec3(0.17, 0.42, 0.80), vec3(0.27, 0.45, 0.76), low), smoothstep(0.08, 0.68, h));
        c += mix(vec3(0.14, 0.13, 0.10), vec3(0.32, 0.20, 0.07), low) * pow(s, 6.0) + vec3(0.36, 0.29, 0.18) * pow(s, 60.0);
        vec2 w = d.xz / (h + 0.10) * 0.62 + time * vec2(0.0021, 0.0009);
        float show = smoothstep(0.015, 0.13, h);
        if (show > 0.0) {
          float k = cover(w, 6), thick = cover(w - sun.xz * 0.16, 4);                       // cloud between here and the sun: that side is in shade
          float shade = clamp(k * 0.55 + thick * 0.75 - 0.35, 0.0, 1.0);
          vec3 bright = mix(vec3(1.0, 0.995, 0.98), vec3(1.0, 0.94, 0.84), low), dark = mix(vec3(0.66, 0.72, 0.81), vec3(0.62, 0.60, 0.68), low);
          vec3 cloud = mix(bright, dark, shade) + bright * pow(s, 10.0) * (1.0 - k) * 0.5;                   // edges light up near the sun
          float cirrus = smoothstep(0.45, 0.95, fbm(d.xz / (h + 0.25) * vec2(1.1, 5.0) + 11.0, 4)) * 0.28;
          c = mix(c, bright, cirrus * show); c = mix(c, mix(cloud, c, 0.12), k * show);
        }
        c += smoothstep(0.99935, 0.99965, s) * 1.6;
        gl_FragColor = vec4(c, 1.0);
      }`,
  });
}

/* ── racing line ── */
const streaks = () => canvas(256, 512, g => {                                            // rubber lies in streaks along the road
  const R = rng(31); g.fillStyle = "#fff"; g.fillRect(0, 0, 256, 512);
  for (let i = 0; i < 520; i++) { const x = R() * 256, w = 0.6 + R() * 3, y = R() * 512, l = 80 + R() * 380; g.fillStyle = `rgba(0,0,0,${0.05 + R() * 0.16})`; g.fillRect(x, y, w, l); g.fillRect(x, y - 512, w, l); }
}, true, false);
const COLS = [[-2.0, 0], [-1.25, 0.72], [-0.75, 1], [-0.3, 0.55], [0.3, 0.55], [0.75, 1], [1.25, 0.72], [2.0, 0]];
function rubber(T) {
  const L = racingLine(T), P = speedProfile(T, CARS[0]), n = T.n, wear = new Float32Array(n), pos = [], col = [], uv = [], idx = [], q = {};
  for (let i = 0; i < n; i++) wear[i] = 0.16 + 0.42 * Math.min(1, Math.max(0, -P.a[i] - 3) / 9) + 0.30 * Math.min(1, Math.abs(L.k[i]) * 55);
  for (let pass = 0; pass < 3; pass++) for (let i = 0, old = wear.slice(); i < n; i++) { let s = 0; for (let k = -6; k <= 6; k++) s += old[(i + k + n) % n]; wear[i] = s / 13; }
  const step = 2, rows = Math.floor(n / step), m = COLS.length;
  for (let r = 0; r <= rows; r++) {
    const i = (r % rows) * step;
    COLS.forEach(([o, a], c) => {
      const d = Math.max(-T.wL[i] + 0.1, Math.min(T.wR[i] - 0.1, L.off[i] + o)); T.at(i * T.step, d, q);
      pos.push(q.x, 0.012, q.z); col.push(0.012, 0.012, 0.014, a * wear[i]); uv.push(c / (m - 1), r * step * T.step / 26);
      if (r < rows && c < m - 1) { const k = r * m + c; idx.push(k, k + 1, k + m, k + 1, k + m + 1, k + m); }
    });
  }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 4)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const mat = new THREE.MeshBasicMaterial({ alphaMap: streaks(), vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, toneMapped: false });
  mat.map = null; const mesh = new THREE.Mesh(g, mat); mesh.name = "rubber"; mesh.renderOrder = -3; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false;
  return mesh;
}

export function dressTrack(scenery, track) {
  if (scenery.dressed) return; scenery.dressed = true;
  const plain = scenery.sky.material, low = DAY.sun[1] < 0.6; plain.map?.dispose(); plain.dispose();
  scenery.sky.material = cloudSky(low); scenery.group.add(rubber(track));
}

/* ── asphalt: stones in dark binder; red = brightness, 0.5 = no change ── */
export const asphalt = () => {
  const t = canvas(512, 512, g => {
    const R = rng(77); g.fillStyle = "#6e6e6e"; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 15000; i++) {
      const x = R() * 512, y = R() * 512, r = 0.7 + R() * R() * 3.2, v = 70 + R() * 130 | 0, a = R() * 3, e = 0.6 + R() * 0.4; g.fillStyle = `rgb(${v},${v},${v})`;
      for (const dx of [0, x < 8 ? 512 : x > 504 ? -512 : 0]) for (const dy of [0, y < 8 ? 512 : y > 504 ? -512 : 0]) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * e, a, 0, 7); g.fill(); }
    }
  }, true, false); t.anisotropy = 16; return t;
};

/* ── paint that mirrors the track ── */
// A small picture of the surroundings on the six sides of a cube round the car, two sides renewed per frame.
export function createReflections(renderer) {
  const rt = new THREE.WebGLCubeRenderTarget(256, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); rt.isXRRenderTarget = true; rt.texture.encoding = THREE.sRGBEncoding; rt.texture.internalFormat = "RGBA8";
  const cube = new THREE.CubeCamera(0.3, 2500, rt), sides = cube.children, uniform = { value: rt.texture }, toSun = { value: new THREE.Vector3() }, strength = { value: 0 }, mark = { value: 0 }; let next = 0, ready = false;
  return {
    strength, mark, toSun,                                       // mark: only while the picture is being drawn, or the page would show through the paint
    adopt(model, mirrors) {
      model.group.traverse(m => {
        if (m.name === "window" && mirrors && !m.material.userData.live) {      // clear glass: the flatter you look along it, the more it mirrors
          m.material.userData.live = true;
          m.material.onBeforeCompile = sh => {
            sh.uniforms.tLive = uniform; sh.uniforms.uLive = strength;
            sh.fragmentShader = "uniform samplerCube tLive; uniform float uLive;\n" + sh.fragmentShader.replace("#include <output_fragment>", `{
              vec3 vw = normalize(vViewPosition), rw = inverseTransformDirection(reflect(-vw, geometryNormal), viewMatrix); float facing = max(dot(geometryNormal, vw), 0.0), f = uLive * (0.05 + 0.80 * pow(1.0 - facing, 4.0));
              float a = mix(diffuseColor.a, 1.0, f); outgoingLight = mix(outgoingLight * diffuseColor.a, pow(textureCube(tLive, rw, 1.0).rgb, vec3(2.2)) * 1.15, f) / a; diffuseColor.a = a; }
              #include <output_fragment>`);
          };
          m.material.customProgramCacheKey = () => "window-live"; m.material.needsUpdate = true; return;
        }
        if (!m.isMesh || !["paint", "body"].includes(m.name) || m.material.transparent || m.material.userData.live) return;
        const mat = m.material, compile = mat.onBeforeCompile, key = mat.customProgramCacheKey(); mat.userData.live = true;
        mat.onBeforeCompile = (sh, r) => {
          compile(sh, r); sh.uniforms.tLive = uniform; sh.uniforms.toSun = toSun; sh.uniforms.uLive = strength; sh.uniforms.uMark = mark;
          sh.fragmentShader = "uniform samplerCube tLive; uniform vec3 toSun; uniform float uLive, uMark;\n" + sh.fragmentShader.replace("#include <dithering_fragment>", "#include <dithering_fragment>\n if (uMark > 0.5) gl_FragColor.a = 0.5 * smoothstep(0.02, 0.40, dot(inverseTransformDirection(geometryNormal, viewMatrix), toSun));"   // how squarely the paint faces the sun, for the shadow pass
            );
          if (mirrors) sh.fragmentShader = sh.fragmentShader.replace("#include <output_fragment>", `{
            vec3 vw = normalize(vViewPosition), rw = inverseTransformDirection(reflect(-vw, geometryNormal), viewMatrix); float glossy = 1.0 - smoothstep(0.12, 0.55, vSurf.x), facing = max(dot(geometryNormal, vw), 0.0);
            ${m.name === "paint" ? "glossy = 1.0;" : ""}
            vec3 live = pow(textureCube(tLive, rw, 1.0).rgb, vec3(2.2)), soft = pow(textureCube(tLive, rw, 4.0).rgb, vec3(2.2)); float f = 0.05 + 0.80 * pow(1.0 - facing, 4.0);
            outgoingLight = mix(outgoingLight, live * 1.15, uLive * f * glossy * smoothstep(0.02, 0.10, facing)) + soft * diffuseColor.rgb * vSurf.y * glossy * 0.35 * uLive; }
            #include <output_fragment>`);
        };
        mat.customProgramCacheKey = () => key + "-live-" + m.name + mirrors; mat.needsUpdate = true;
      });
    },
    draw(scene, me, scenery, forget) {
      const p = me.group.position, sky = scenery.sky.position.clone(); cube.position.set(p.x, 0.9, p.z); cube.updateMatrixWorld(true); scenery.sky.position.copy(cube.position);
      const was = me.group.visible; me.group.visible = false;
      for (let i = 0; i < (ready && !forget ? 2 : 6); i++) { renderer.setRenderTarget(rt, next); renderer.clear(); renderer.render(scene, sides[next]); next = (next + 1) % 6; }
      me.group.visible = was; scenery.sky.position.copy(sky); ready = true;
    },
    dispose() { rt.dispose(); },
  };
}
