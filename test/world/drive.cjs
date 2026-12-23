// what the player sees, with the real camera rig: node test/world/drive.cjs ids chase,driver land,port [s] [speed] [brake] [steer]
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const [, , ids = "one1,gt3rs,amggt,murcielago,p1gtr", views = "chase,driver", sizes = "land", s0 = "300", speed = "45", brake = "0", steer = "0", tag = ""] = process.argv;
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 }, deviceScaleFactor: +(process.env.DPR || 1) });
  p.on("console", m => /GPU stall/.test(m.text()) || console.log(m.text())); p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  await p.goto(s.url + "/test/world/track.html" + (process.env.LOOK ? "?look=1" : "")); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  await p.evaluate(async () => {
    const THREE = window.THREE, { createCarModel } = await import("/js/carmodel.js"), { createCameraRig } = await import("/js/camera.js"), { CARS, carById } = await import("/js/cars.js");
    const { track, sc } = api, scene = new THREE.Scene(); scene.add(sc.group); scene.fog = sc.fog; scene.environment = null;
    const r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.outputEncoding = THREE.sRGBEncoding; r.toneMapping = THREE.ACESFilmicToneMapping;
    r.domElement.style.cssText = "position:fixed;left:0;top:0;z-index:9"; document.body.appendChild(r.domElement);
    const cam = new THREE.PerspectiveCamera(60, 1, 0.1, 2500), rig = createCameraRig(cam), made = {};
    const get = (id, lod) => made[id + lod] || (made[id + lod] = createCarModel(id, { lod }));
    const state = (id, s, d, o) => { const q = track.at(s, d); return Object.assign({ id, spec: carById(id), x: q.x, z: q.z, h: q.h, speed: 45, vx: 0, vz: 0, yawRate: 0, steer: 0, wheelSteer: 0, wheelSpin: 1, brake: 0, throttle: 1, handbrake: 0, pitch: 0, roll: 0, bump: 0, slip: 0, gear: 4, rpm: 0.72, drifting: false, draft: 0, surface: "road", isPlayer: true }, o); };
    window.drive = (id, view, o) => {
      r.setPixelRatio(devicePixelRatio); r.setSize(innerWidth, innerHeight); const aspect = innerWidth / innerHeight; cam.aspect = aspect; cam.updateProjectionMatrix();
      for (const k in made) scene.remove(made[k].group);
      const me = state(id, o.s, 0, { speed: o.speed, brake: o.brake, wheelSteer: o.steer * 0.35, steer: o.steer, yawRate: -o.steer * 0.35, slip: o.slip || 0 }); me.vx = Math.cos(me.h) * me.speed; me.vz = -Math.sin(me.h) * me.speed;
      const m = get(id, "hi"); scene.add(m.group); m.setDriverView(view === "driver");
      const others = CARS.filter(c => c.id !== id).map((c, i) => { const q = get(c.id, "lo"); q.update(state(c.id, o.s + 11 + i * 9, i % 2 ? 3 : -2.6, { brake: o.brake }), 1 / 60); scene.add(q.group); return q; });
      rig.mode = view; rig.snap(me); sc.update(cam, 0);
      for (let k = 0; k < 90; k++) { rig.update(me, 1 / 60, { look: +(new URLSearchParams(location.search).get("look") || 0) || o.look || 0, aspect }); m.update(me, 1 / 60); if (k > 80) r.render(scene, cam); }
      const out = { calls: r.info.render.calls, tris: r.info.render.triangles, fov: Math.round(cam.fov * 10) / 10 };
      if (view === "driver") {                                        // share of the frame the car leaves free
        const gl = r.getContext(), W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, a = new Uint8Array(W * H * 4), b2 = new Uint8Array(W * H * 4);
        sc.group.visible = false; others.forEach(q => q.group.visible = false); scene.background = new THREE.Color(1, 0, 1); r.toneMapping = 0; r.render(scene, cam); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, a); out.own = r.info.render.calls; out.ownTris = r.info.render.triangles;
        let n = 0; for (let i = 0; i < a.length; i += 4) if (a[i] > 245 && a[i + 1] < 12 && a[i + 2] > 245) n++; out.clear = Math.round(n / (W * H) * 1000) / 10;
        sc.group.visible = true; others.forEach(q => q.group.visible = true); scene.background = null; r.toneMapping = THREE.ACESFilmicToneMapping; r.render(scene, cam);
      }
      return out;
    };
  });
  for (const size of sizes.split(",")) {
    await p.setViewportSize(size === "port" ? { width: 390, height: 844 } : { width: 844, height: 390 });
    for (const id of ids.split(",")) for (const v of views.split(",")) {
      console.log(id, v, size, JSON.stringify(await p.evaluate(([id, v, o]) => drive(id, v, o), [id, v, { s: +s0, speed: +speed, brake: +brake, steer: +steer }])));
      await p.screenshot({ path: path.join(__dirname, "shots", `drive-${id}-${v}-${size}${tag}.png`) });
    }
  }
  await b.close(); s.close();
})();
