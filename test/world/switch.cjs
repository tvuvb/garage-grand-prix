// switching circuits must leave nothing behind: Monza built after Budapest looks exactly as built alone,
// and disposing the group the way main.js does frees every texture and geometry
const { chromium } = require("playwright"), serve = require("./serve.cjs");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } });
  p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  await p.goto(`${s.url}/test/world/track.html`); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  console.log(await p.evaluate(async () => {
    const { createScenery } = await import("../../js/scenery.js"), { getTrack } = await import("../../js/tracks.js"), THREE = window.THREE;
    const r = new THREE.WebGLRenderer({ antialias: false }); r.setSize(844, 390, false); r.outputEncoding = THREE.sRGBEncoding;
    const cam = new THREE.PerspectiveCamera(60, 844 / 390, 0.1, 2500), out = [];
    const view = id => {
      const t = getTrack(id), sc = createScenery(t, { quality: 1 }), scene = new THREE.Scene(); scene.add(sc.group); scene.fog = sc.fog;
      const a = t.at(-30, 0), c = t.at(0, 0); cam.position.set(a.x, 2.2, a.z); cam.lookAt(c.x, 1, c.z); sc.update(cam, 0); r.render(scene, cam);
      const png = r.domElement.toDataURL(), held = { ...r.info.memory };
      sc.group.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); });
      return { png, held, left: { ...r.info.memory } };
    };
    const a = view("monza"), b = view("budapest"), c = view("monza"), d = view("budapest");
    return JSON.stringify({ monzaSame: a.png === c.png, budapestSame: b.png === d.png, afterDispose: [a.left, b.left, c.left, d.left] });
  }));
  await b.close(); s.close();
})();
