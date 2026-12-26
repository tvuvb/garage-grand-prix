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

    // the garage shows the record and the medals
    const garage = async () => { await page.goto(server.url); await page.waitForFunction(() => window.__game?.mode === "menu" && !document.querySelector(".record").hidden, null, { timeout: 90000 }); return page.evaluate(() => { const r = document.querySelector(".record"); return { best: r.querySelector("p b").textContent, won: r.querySelectorAll(".won").length, all: r.querySelectorAll("li").length }; }); };
    await page.evaluate(() => { const s = JSON.parse(localStorage.getItem("garage-gp")); localStorage.setItem("garage-gp", JSON.stringify({ ...s, car: "one1", track: "monza" })); });
    assert.deepEqual(await garage(), { best: "1:29.00", won: 3, all: 3 }, "the garage shows the record and its medals");

    // A whole lap, driven by the computer through the game's own loop, leaves a medal and a ghost. A tick covers many steps so that it takes seconds.
    await page.evaluate(() => localStorage.removeItem("garage-gp-best")); await page.evaluate(() => localStorage.setItem("garage-gp-best", "{}"));
    await start("gt3rs");
    assert.equal(await page.evaluate(() => __game.ghost), null, "no ghost before there is a record");
    assert.match(await page.evaluate(() => document.querySelector(".goal").textContent), /^Bronze/);
    await page.evaluate(async () => {
      const { createDriver, driveAI } = await import("./js/ai.js"), r = __game.race, D = createDriver(r.player, r.track, Math.random, { pace: .92, throttle: 1, err: 0, spread: 0 }); D.form = 1; D.bias = 0;
      const step = r.step; r.step = dt => step(dt, driveAI(D, r.cars, dt, { go: true }));
      const { __game: g } = window; window.toast = []; new MutationObserver(() => window.toast.push(document.querySelector(".toast").textContent)).observe(document.querySelector(".toast"), { childList: true });
      g.renderer.render = () => {};                                       // nothing to look at: leave the time to the driving
    });
    await page.evaluate(() => { window.hurry = setInterval(() => { for (let i = 0; i < 40; i++) __game.tick(1 / 30); }, 0); });
    await page.waitForFunction(() => __game.race.player.lap > 1, null, { timeout: 60000 }); await page.evaluate(() => clearInterval(window.hurry));
    const after = await page.evaluate(() => ({ toast: window.toast, best: JSON.parse(localStorage.getItem("garage-gp-best"))["monza/gt3rs"], ghost: JSON.parse(localStorage.getItem("garage-gp-ghost/monza/gt3rs")), playing: __game.replay?.time }));
    assert(after.toast.includes("Silver medal"), "a silver lap says so: " + after.toast); assert.equal(after.ghost.time, after.best); assert.equal(after.playing, after.best, "the new ghost drives at once");
    await start("gt3rs"); assert.equal(await page.evaluate(() => __game.replay?.time), after.best, "the ghost is there next time");
    await page.evaluate(() => { const b = JSON.parse(localStorage.getItem("garage-gp-best")); b["monza/gt3rs"] -= 1; localStorage.setItem("garage-gp-best", JSON.stringify(b)); });
    await start("gt3rs"); assert.equal(await page.evaluate(() => __game.replay), null, "a ghost that is not the record stays away");
    assert.deepEqual(errors, []);
    console.log("ok  records and medals in the garage, a medal and a ghost from a driven lap, and the ghost only with its record");
    console.log("ok  saved best, missing splits, improved record, live comparison after reload and separate cars");
  } finally {
    await browser.close(); server.close();
  }
})().catch(e => { console.error(e); process.exit(1); });
