// drifting, braking, gravel, grass, wall sparks and slipstream: node test/world/fx.cjs
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } });
  p.on("pageerror", e => console.log("ERR", e.stack || e.message)); p.on("console", m => !/GPU stall/.test(m.text()) && console.log(m.text()));
  await p.goto(s.url + "/test/world/track.html"); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  for (const [name, at, extra] of [
    ["drift", 2300, { drifting: true, slip: 0.8, yaw: -0.45, surface: "road", hit: true }],
    ["gravel", 1850, { surface: "gravel", d: -12, slip: 0.2 }],
    ["grass", 4400, { surface: "grass", d: 9 }],
    ["draft", 4300, { draft: 1, surface: "road", brake: 1 }]]) {
    console.log(name, JSON.stringify(await p.evaluate(([at, extra]) => api.drive(at, 70, extra), [at, extra])));
    await p.screenshot({ path: path.join(__dirname, "shots", `fx-${name}.png`) });
  }
  await b.close(); s.close();
})();
