// free-camera checks: node test/world/air.cjs
const { chromium } = require("playwright"), serve = require("./serve.cjs"), path = require("path");
(async () => {
  const s = await serve(), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 844, height: 390 } });
  p.on("pageerror", e => console.log("ERR", e.stack || e.message));
  await p.goto(s.url + "/test/world/track.html"); await p.waitForFunction("window.ready", null, { timeout: 90000 });
  // [name, lap distance looked at, camera back, camera side, height]
  for (const [name, at, back, side, up] of [["bridge", 3050, 55, 45, 30], ["start", 0, 150, -70, 60], ["ascari", 3700, 120, 60, 80], ["rettifilo", 660, 90, 0, 70], ["parabolica", 5000, 100, -30, 60], ["far", 2000, 500, 200, 450]]) {
    await p.evaluate(([at, back, side, up]) => {
      const T = api.track, a = T.at(at, 0), c = T.at(at - back, 0), rx = Math.sin(a.h), rz = Math.cos(a.h);
      const fx = Math.cos(a.h), fz = -Math.sin(a.h);
      api.shot(at, { eye: [a.x - fx * back + rx * side, up, a.z - fz * back + rz * side], at: [a.x, 0, a.z] });
    }, [at, back, side, up]);
    await p.screenshot({ path: path.join(__dirname, "shots", `air-${name}.png`) });
  }
  await b.close(); s.close();
})();
