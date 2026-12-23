// Exercise the real race, HUD and storage together without waiting several minutes for full laps.
const { chromium } = require("playwright"), serve = require("./server.cjs");
const path = require("path"), assert = require("node:assert/strict");

(async () => {
  const server = await serve(path.resolve(__dirname, "../..")), browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.addInitScript(() => {
      if (!localStorage.getItem("garage-gp-best")) localStorage.setItem("garage-gp-best", JSON.stringify({ "monza/one1": 90 }));
    });
    async function start(carId = "one1") {
      await page.goto(server.url);
      await page.waitForFunction(() => window.__game?.mode === "menu", null, { timeout: 90000 });
      await page.evaluate(carId => __game.startRace({ carId, trackId: "monza", mode: "trial", laps: 999 }), carId);
    }
    // Sample one 40 m split or cross the line at the requested lap time.
    const sample = (seconds, finish = false) => page.evaluate(async ({ seconds, finish }) => {
      const r = __game.race, c = r.player, t = r.track, pos = t.at(finish ? -.1 : 410, 0), speed = finish ? 60 : 0;
      Object.assign(c, { x: pos.x, z: pos.z, h: pos.h, speed, vx: speed * Math.cos(pos.h), vz: -speed * Math.sin(pos.h) });
      t.locate(c.x, c.z, null, c.track);
      c.sim.running = true;
      c.sim.lastS = c.track.s;
      c.sim.dist = (c.lap - 1) * t.length + c.track.s;
      r.time = c.sim.lapStart + seconds - (finish ? .1 / speed : 0);
      r.step(1 / 120);
      await new Promise(requestAnimationFrame);
      const delta = document.querySelector(".delta");
      return { best: document.querySelector(".times .best").textContent, hidden: delta.hidden,
        label: delta.querySelector("span").textContent, value: delta.querySelector("b").textContent };
    }, { seconds, finish });

    await start();
    assert.equal((await sample(10)).hidden, true);
    assert.equal((await sample(100, true)).value, "+10.00");
    assert.equal((await sample(9)).hidden, true, "a slower lap cannot supply the missing record splits");
    const slower = await sample(99, true);
    assert.equal(slower.best, "1:30.00");
    assert.equal(slower.value, "+9.00");
    await sample(8);
    assert.equal((await sample(89, true)).value, "−1.00");
    await start();
    const live = await sample(9);
    assert(!live.hidden && live.label === "To best" && Math.abs(Number(live.value) - 1) < .1);
    await start("gt3rs");
    assert.equal((await sample(9)).hidden, true, "records stay separate for each car");
    assert.deepEqual(errors, []);
    console.log("ok  saved best, missing splits, improved record, live comparison after reload and separate cars");
  } finally {
    await browser.close(); server.close();
  }
})().catch(e => { console.error(e); process.exit(1); });
