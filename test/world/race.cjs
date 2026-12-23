// the real race simulation driving these models, scenery and effects: node test/world/race.cjs
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } });
  const errors = []; p.on("pageerror", e => errors.push(e.message)); p.on("console", m => m.type() === "error" && errors.push(m.text()));
  await p.goto(s.url + "/test/world/track.html"); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  const out = await p.evaluate(async () => {
    const THREE = window.THREE, { createRace } = await import("/js/race.js"), { createCarModel } = await import("/js/carmodel.js"), { createEffects } = await import("/js/effects.js");
    const track = api.track, sc = api.sc, scene = new THREE.Scene(); scene.add(sc.group); scene.fog = sc.fog;
    const race = createRace({ track, playerId: "one1", laps: 1, seed: 4 }), fx = createEffects(track); scene.add(fx.group);
    const models = race.cars.map(c => { const m = createCarModel(c.id, { lod: c.isPlayer ? "hi" : "lo" }); scene.add(m.group); return m; });
    const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.outputEncoding = THREE.sRGBEncoding; r.toneMapping = THREE.ACESFilmicToneMapping; r.setSize(innerWidth, innerHeight);
    r.domElement.style.cssText = "position:fixed;left:0;top:0;z-index:9"; document.body.appendChild(r.domElement);
    const cam = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 2500);
    const draw = () => { const c = race.player, fx_ = Math.cos(c.h), fz = -Math.sin(c.h); cam.position.set(c.x - fx_ * 6, 2.2, c.z - fz * 6); cam.lookAt(c.x + fx_ * 8, 1, c.z + fz * 8); sc.update(cam); r.render(scene, cam); };
    window.go = seconds => {
      let maxCalls = 0, maxTris = 0; const types = {};
      for (let k = 0; k < seconds * 60; k++) {
        race.step(1 / 120, {}); race.step(1 / 120, { throttle: 1, steer: 0, brake: 0 });
        race.cars.forEach((c, i) => models[i].update(c, 1 / 60));
        sc.setLights(race.phase === "countdown" ? Math.min(5, Math.floor((3 - race.countdown) / 0.6) + 1) : 0);
        draw.call; const c = race.player; cam.position.set(c.x - Math.cos(c.h) * 6, 2.2, c.z + Math.sin(c.h) * 6); cam.lookAt(c.x, 1, c.z);
        fx.update(race, 1 / 60, cam); for (const e of race.events) types[e.type] = (types[e.type] || 0) + 1; race.events.length = 0;
        if (k % 60 === 59) { draw(); maxCalls = Math.max(maxCalls, r.info.render.calls); maxTris = Math.max(maxTris, r.info.render.triangles); }
      }
      draw(); return { maxCalls, maxTris, types, player: { s: Math.round(race.player.track.s), speed: Math.round(race.player.speed) } };
    };
    return go(1);
  });
  console.log("grid", JSON.stringify(out)); await p.screenshot({ path: path.join(__dirname, "shots", "race-grid.png") });
  console.log("after 25 s", JSON.stringify(await p.evaluate(() => go(25)))); await p.screenshot({ path: path.join(__dirname, "shots", "race-running.png") });
  console.log("errors", errors);
  await b.close(); s.close();
})();
