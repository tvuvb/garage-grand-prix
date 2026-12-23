// scenery draw calls, triangles and build time all round a lap: node test/world/budget.cjs [track] [quality]
const { chromium } = require("playwright"), serve = require("./serve.cjs");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } });
  p.on("pageerror", e => console.log("ERR", e.stack || e.message)); p.on("console", m => !/GPU stall/.test(m.text()) && console.log("console:", m.text()));
  const id = process.argv[2] || "monza", q = process.argv[3] || "1";
  await p.goto(`${s.url}/test/world/track.html?q=${q}&track=${id}`); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  const r = await p.evaluate(async () => {
    const { createScenery } = await import("../../js/scenery.js");
    const ms = []; for (let i = 0; i < 7; i++) { const t = performance.now(); createScenery(api.track, { quality: +new URLSearchParams(location.search).get("q") }); ms.push(performance.now() - t); }
    let n = 0, calls = 0, tris = 0, mc = 0, mt = 0, at = 0;
    for (let d = 0; d < api.track.length; d += 50) { const c = api.cost(d); n++; calls += c.calls; tris += c.tris; if (c.calls > mc) mc = c.calls; if (c.tris > mt) { mt = c.tris; at = d; } }
    return { buildMs: Math.round(ms.sort((a, b) => a - b)[3]), meanCalls: Math.round(calls / n), maxCalls: mc, meanTris: Math.round(tris / n), maxTris: mt, maxAt: at };
  });
  console.log(id, "q" + q, JSON.stringify(r));
  await b.close(); s.close();
})();
