// quick look at single views: node test/world/look.cjs ids views lods [brake] ; output test/world/shots/look-*.png
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const [ids, views, lods, brake] = [process.argv[2] || "one1,gt3rs,amggt,murcielago,p1gtr", process.argv[3] || "rear,rq,q,side", process.argv[4] || "hi", +(process.argv[5] || 0)];
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 800, height: 450 } });
  p.on("console", m => /GPU stall/.test(m.text()) || console.log(m.text())); p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  await p.goto(s.url + "/test/world/cars.html"); await p.waitForFunction("window.ready", null, { timeout: 60000 });
  for (const id of ids.split(",")) for (const lod of lods.split(",")) for (const v of views.split(",")) {
    const i = await p.evaluate(([id, lod, v, brake]) => api.car(id, lod, v, { brake, wheelSteer: v === "q" ? 0.3 : 0 }), [id, lod, v, brake]); if (v === views.split(",")[0]) console.log(id, lod, i.tris, i.calls, i.ms + " ms");
    await p.screenshot({ path: path.join(__dirname, "shots", `look-${id}-${lod}-${v}.png`) });
  }
  await b.close(); s.close();
})();
