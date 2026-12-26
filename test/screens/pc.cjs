// node test/screens/pc.cjs [ultra | many]   (one half only)
// The PC version: starts by itself on a computer and never on a phone; Ultra draws a race without errors; a sim wheel (a pretend one) drives the car.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), fs = require("fs"), assert = require("assert");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");
const read = f => fs.readFileSync(path.join(ROOT, f), "utf8"), named = (f, re) => [...read(f).matchAll(re)].map(m => m[1]);
const DETAILED = [...named("js/carmodel.js", /models\/pc\/(\w+)\.js/g), ...named("js/pc/cars.js", /spec: \{ id: "(\w+)"/g)];
const ok = (pass, what) => { assert(pass, what); console.log("ok  " + what); };

async function open(browser, url, options) {
  const ctx = await browser.newContext(options); const page = await ctx.newPage(), errors = [], files = [];
  page.on("pageerror", e => errors.push(e.message)); page.on("console", m => m.type() === "error" && !/favicon|404/.test(m.text()) && errors.push(m.text()));
  page.on("request", r => files.push(new URL(r.url()).pathname));
  await page.addInitScript(() => {
    const axes = [0, 0, 1, 0, 0, 1], buttons = Array.from({ length: 24 }, () => ({ value: 0, pressed: false }));
    window.wheel = { id: "Logitech G29 Driving Force Racing Wheel", index: 0, connected: true, mapping: "", axes, buttons };
    navigator.getGamepads = () => [window.wheel];
  });
  await page.goto(url); await page.waitForFunction(() => window.__game?.mode === "menu", null, { timeout: 90000 });
  return { ctx, page, errors, files };
}

(async () => {
  const server = await serve(ROOT), browser = await chromium.launch();
  try {
    if (process.argv[2] !== "many") {
    const phone = await open(browser, server.url, { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
    ok(!phone.files.some(f => /\/js\/pc\/(render|look|hud|cars)|\/models\/pc\/|pc\.css/.test(f)), "a phone loads none of the PC files");
    ok(await phone.page.evaluate(() => !__game.picture && __game.settings.quality === 1 && !document.body.classList.contains("pc")), "a phone keeps its own graphics and controls");
    ok(await phone.page.evaluate(() => __game.CARS.length === 5 && !document.querySelector(".classes, .rivals")), "a phone keeps its five cars, which all race together");
    const seen = await phone.page.evaluate(async () => { const { createCarModel, loadModels } = await import("/js/carmodel.js"); await loadModels(); return __game.CARS.map(c => ["hi", "lo"].map(lod => { let tris = 0, glass = 0; const m = createCarModel(c.id, { lod }); m.group.traverse(q => { if (q.isMesh) tris += q.geometry.index ? q.geometry.index.count / 3 : 0; if (q.name === "window") glass++; }); m.dispose(); return [tris, glass]; })); });
    ok(seen.every(([hi, lo]) => hi[0] > 50000 && hi[1] === 1 && lo[0] > 10000 && lo[1] === 0) && !phone.files.some(f => /\/models\/pc\//.test(f)), "a phone's own car has clear windows, its rivals are plain and lighter, and none of it is a PC file");
    await phone.ctx.close();

    const { ctx, page, errors, files } = await open(browser, server.url, { viewport: { width: 640, height: 360 } });
    ok(await page.evaluate(() => !!__game.picture && __game.settings.quality === 2), "a computer starts on Ultra");
    ok(await page.locator('[data-seg="set:quality"] button').count() === 3 && !await page.locator('[data-switch="driftButton"]').count(), "Settings offers Ultra and leaves out the thumb controls");
    for (const id of DETAILED) {
      const glass = await page.evaluate(async id => { const { createCarModel, loadModels } = await import("/js/carmodel.js"); await loadModels([id]); return ["hi", "lo"].map(lod => { let n = 0; const m = createCarModel(id, { lod }); m.group.traverse(q => { if (q.name === "window") n++; }); m.dispose(); return n; }); }, id);
      ok(glass[0] === (id === "slr722" ? 0 : 1) && glass[1] === 0, `${id} has clear windows up close (the open 300 SLR has none), its light version is plain`);
      ok(files.some(f => f.endsWith(`/models/pc/${id}.js`)) && !files.some(f => f.endsWith(`/models/${id}.js`)), `a computer loads the detailed ${id} instead of the phone's`);
    }
    await page.click('[data-act="go"]'); await page.waitForFunction(() => __game.race?.phase === "racing", null, { timeout: 90000 });
    const car = () => page.evaluate(() => { const c = __game.race.player; return { time: __game.race.time, speed: c.speed, throttle: c.throttle, brake: c.brake, steer: c.steer }; });
    const until = t => page.waitForFunction(t => __game.race.time >= t, t, { timeout: 120000 });
    await page.evaluate(() => { wheel.axes[2] = -1; }); await until(2.5);
    const fast = await car(); ok(fast.throttle > 0.95 && fast.speed > 12, `the wheel's throttle pedal pulls the car away (${Math.round(fast.speed * 3.6)} km/h)`);
    ok(await page.evaluate(() => __game.race.cars.length >= 5 && __game.race.cars.every(c => c.spec.cls === __game.race.player.spec.cls) && document.querySelectorAll(".board li").length === __game.race.cars.length) && await page.locator(".board li.me").count() === 1, "the race keeps to the player's class and the standings board lists its cars");
    ok(await page.evaluate(() => { const g = document.querySelector("#view").getContext("webgl2"); __game.renderer.setRenderTarget(null); return g.getError() === 0; }), "the picture is drawn without graphics errors");
    fs.mkdirSync(OUT, { recursive: true }); await page.screenshot({ path: path.join(OUT, "pc-chase.png") });
    await page.evaluate(() => __game.setCamera("driver")); await until((await car()).time + 0.3); await page.screenshot({ path: path.join(OUT, "pc-driver.png") });
    await page.evaluate(() => { wheel.axes[2] = 1; wheel.axes[5] = 0; wheel.axes[0] = 0.4; }); const t = (await car()).time; await until(t + 0.5);
    const slow = await car(); ok(slow.throttle < 0.05 && Math.abs(slow.brake - 0.5) < 0.05, "half the brake pedal is half the brake"); ok(slow.steer > 0.25 && slow.steer < 0.45, "the wheel steers by the amount it is turned");
    // from Ultra to High in the middle of a race: the cars must stay solid (Ultra keeps a note in the paint's see-through channel)
    await page.evaluate(() => { __game.setCamera("chase"); __game.applySetting("quality", 1); });
    const solid = await page.evaluate(() => new Promise(done => { let n = 0; const look = () => { if (++n < 4) return requestAnimationFrame(look); const g = document.querySelector("#view").getContext("webgl2"), w = g.drawingBufferWidth, h = g.drawingBufferHeight, b = new Uint8Array(w * h * 4); g.bindFramebuffer(g.FRAMEBUFFER, null); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, b); let low = 0, lit = 0; for (let i = 0; i < b.length; i += 4) { if (b[i + 3] < 250) low++; if (b[i] > 20) lit++; } done({ low, lit }); }; requestAnimationFrame(look); }));
    ok(solid.lit > 10000 && solid.low === 0, `Ultra can be switched off during a race (${solid.low} see-through pixels)`); await page.evaluate(() => __game.applySetting("quality", 2));
    await page.keyboard.press("Escape"); ok(await page.evaluate(() => __game.mode) === "pause", "Esc pauses");
    ok(!errors.length, ["no page or console errors", ...errors].join("\n  found: ")); await ctx.close();

    }
    if (process.argv[2] === "ultra") return;
    // more cars than fit on the grid, in classes
    const big = await open(browser, server.url, { viewport: { width: 640, height: 360 } }), P = big.page, total = DETAILED.length;
    const got = () => new Set(big.files.filter(f => /\/models\/(pc\/)?\w+\.js$/.test(f) && !/grandstand|tribune/.test(f))).size, chosen = () => P.evaluate(() => __game.CARS.find(c => c.id === __game.settings.car).cls);
    const dots = () => P.locator(".dots button:visible").count(), shot = n => P.screenshot({ path: path.join(OUT, n) }), raced = () => P.waitForFunction(() => __game.race?.phase === "racing", null, { timeout: 90000 });
    fs.mkdirSync(OUT, { recursive: true });
    ok(got() === 1 && await P.evaluate(() => __game.CARS.length) === total, `with ${total} cars the menu opens after loading one of them`);
    for (const k of ["super", "sport"]) { await P.click(`[data-class="${k}"]`); await P.waitForTimeout(1200); ok(await chosen() === k && await P.locator('[data-class][aria-checked="true"]').getAttribute("data-class") === k && await dots() === await P.evaluate(k => Math.min(7, __game.CARS.filter(c => c.cls === k).length), k) && await P.locator('.dots [aria-current="true"]:visible').count() === 1, `the ${k} button goes to that class, with a dot for each of its cars, seven at most`); }
    ok(got() === 3, "a car loads when it is chosen"); await shot("pc-class-menu.png");
    await P.click('[data-act="go"]'); await raced();
    ok(await P.evaluate(() => __game.race.cars.length === 5 && __game.race.cars.every(c => c.spec.cls === "sport")) && got() === 7, "a sport class race has the five sport cars and loads only those"); await shot("pc-class-race.png");
    await P.keyboard.press("Escape"); await P.click('.pause [data-act="quit"]'); await P.click('[data-seg="rivals"] [data-v="all"]'); await P.click('[data-act="go"]'); await raced();
    ok(await P.evaluate(() => __game.race.cars.length === 6 && __game.race.player.spec.cls === "sport" && __game.race.cars.some(c => c.spec.cls !== "sport")), "All classes brings five cars from any class");
    ok(await P.evaluate(() => { const g = document.querySelector("#view").getContext("webgl2"); __game.renderer.setRenderTarget(null); return g.getError() === 0; }) && !big.errors.length, ["drawn on Ultra without errors", ...big.errors].join("\n  found: "));
    await big.ctx.close();
    console.log("all passed");
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e); process.exit(1); });
