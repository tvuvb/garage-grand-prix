// screenshots of every car: node test/world/cars.cjs [ids] ; output in test/world/shots
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 800, height: 450 } });
  p.on("console", m => console.log("console:", m.text())); p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  await p.goto(s.url + "/test/world/cars.html"); await p.waitForFunction("window.ready", null, { timeout: 60000 });
  console.log("loadModels ms", await p.evaluate("api.loadMs"));
  const ids = process.argv[2] ? process.argv[2].split(",") : ["one1", "gt3rs", "amggt", "murcielago", "p1gtr"], out = f => path.join(__dirname, "shots", f);
  for (const id of ids) {
    for (const lod of ["hi", "lo"]) for (const view of ["q", "side", "rear", "rq", "front"]) {
      const info = await p.evaluate(([id, lod, view]) => api.car(id, lod, view, { wheelSteer: view === "q" ? 0.4 : 0, brake: view === "rear" ? 1 : 0 }), [id, lod, view]);
      if (view === "q") console.log(id, lod, JSON.stringify(info));
      await p.screenshot({ path: out(`car-${id}-${lod}-${view}.png`) });
    }
    await p.evaluate(id => api.car(id, "hi", "driver", {}, true), id); await p.screenshot({ path: out(`car-${id}-driver.png`) });
  }
  for (const [w, h, tag] of [[844, 390, "land"], [390, 844, "port"]]) {
    await p.setViewportSize({ width: w, height: h });
    for (const id of ids) { console.log("showroom", id, tag, JSON.stringify(await p.evaluate(id => api.show(id, 0.01), id))); await p.screenshot({ path: out(`show-${id}-${tag}.png`) }); }
  }
  await b.close(); s.close();
})();
