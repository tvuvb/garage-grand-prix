// the finished game itself: starts a race in the real page, drives a few seconds, shoots chase, far and driver views. node test/world/real.cjs [car]
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const id = process.argv[2] || "one1", s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } }), errors = [];
  p.on("pageerror", e => errors.push(e.message)); p.on("console", m => m.type() === "error" && errors.push(m.text()));
  const t = Date.now(); await p.goto(s.url + "/index.html"); await p.waitForFunction("window.__game && window.__game.mode === 'menu'", null, { timeout: 90000 }); console.log("menu after ms", Date.now() - t);
  await p.waitForTimeout(400); await p.screenshot({ path: path.join(__dirname, "shots", `real-${id}-menu.png`) });
  console.log("startRace ms", await p.evaluate(id => { const t = performance.now(); __game.settings.camera = "chase"; __game.startRace({ carId: id, mode: "race", laps: 1, difficulty: 1 }); return Math.round(performance.now() - t); }, id));
  await p.waitForTimeout(9000); await p.screenshot({ path: path.join(__dirname, "shots", `real-${id}-chase.png`) });
  console.log(JSON.stringify(await p.evaluate(() => ({ calls: __game.renderer.info.render.calls, tris: __game.renderer.info.render.triangles }))));
  await p.keyboard.press("c"); await p.waitForTimeout(1500); console.log(await p.evaluate(() => __game.rig.mode)); await p.keyboard.press("c"); await p.waitForTimeout(1500); console.log(await p.evaluate(() => __game.rig.mode));
  await p.screenshot({ path: path.join(__dirname, "shots", `real-${id}-driver.png`) }); console.log("errors", errors);
  await b.close(); s.close();
})();
