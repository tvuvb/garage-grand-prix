// node test/screens/pc.cjs [ultra | many]   (one half only)
// The PC version: starts by itself on a computer and never on a phone; Ultra draws a race without errors; a sim wheel (a pretend one) drives the car.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), fs = require("fs"), assert = require("assert");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");
const read = f => fs.readFileSync(path.join(ROOT, f), "utf8"), named = f => [...read(f).matchAll(/models\/pc\/(\w+)\.js/g)].map(m => m[1]);
const DETAILED = [...new Set([...named("js/carmodel.js"), ...named("js/pc/cars.js")])];                // the ones the game uses
const SPARE = fs.readdirSync(path.join(ROOT, "js/models/pc")).filter(f => f.endsWith(".js")).map(f => f.slice(0, -3)).filter(id => !DETAILED.includes(id));      // models waiting for a place in the game
const ok = (pass, what) => { assert(pass, what); console.log("ok  " + what); };

async function open(browser, url, options, setup) {
  const ctx = await browser.newContext(options); await setup?.(ctx); const page = await ctx.newPage(), errors = [], files = [];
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
    ok(!phone.files.some(f => /\/js\/pc\/(render|look|hud)|\/models\/pc\/|pc\.css/.test(f)), "a phone loads none of the PC files");
    ok(await phone.page.evaluate(() => !__game.picture && __game.settings.quality === 1 && !document.body.classList.contains("pc")), "a phone keeps its own graphics and controls");
    await phone.ctx.close();

    const { ctx, page, errors, files } = await open(browser, server.url, { viewport: { width: 640, height: 360 } });
    ok(await page.evaluate(() => !!__game.picture && __game.settings.quality === 2), "a computer starts on Ultra");
    for (const id of DETAILED) ok(files.some(f => f.endsWith(`/models/pc/${id}.js`)) && !files.some(f => f.endsWith(`/models/${id}.js`)), `a computer loads the detailed ${id} instead of the phone's`);
    ok(await page.locator('[data-seg="set:quality"] button').count() === 3 && !await page.locator('[data-switch="driftButton"]').count(), "Settings offers Ultra and leaves out the thumb controls");
    await page.click('[data-act="go"]'); await page.waitForFunction(() => __game.race?.phase === "racing", null, { timeout: 90000 });
    for (const id of DETAILED) {
      const glass = await page.evaluate(async id => { const { createCarModel } = await import("/js/carmodel.js"); return ["hi", "lo"].map(lod => { let n = 0; const m = createCarModel(id, { lod }); m.group.traverse(q => { if (q.name === "window") n++; }); m.dispose(); return n; }); }, id);
      ok(glass[0] === 1 && glass[1] === 0, `${id} has clear windows up close, its light version is plain`);
    }
    const car = () => page.evaluate(() => { const c = __game.race.player; return { time: __game.race.time, speed: c.speed, throttle: c.throttle, brake: c.brake, steer: c.steer }; });
    const until = t => page.waitForFunction(t => __game.race.time >= t, t, { timeout: 120000 });
    await page.evaluate(() => { wheel.axes[2] = -1; }); await until(2.5);
    const fast = await car(); ok(fast.throttle > 0.95 && fast.speed > 12, `the wheel's throttle pedal pulls the car away (${Math.round(fast.speed * 3.6)} km/h)`);
    ok(await page.locator(".board li").count() === 6 && await page.locator(".board li.me").count() === 1, "the standings board lists all six cars");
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
    // many more cars than fit on the grid: every spare model joins, driving like the 963
    const more = read("js/pc/cars.js") + `\nfor (const id of ${JSON.stringify(SPARE)}) MORE.push({ ...MORE[0], spec: { ...MORE[0].spec, id, name: id }, model: new URL("../models/pc/" + id + ".js", import.meta.url).href });`;
    const big = await open(browser, server.url, { viewport: { width: 640, height: 360 } }, c => c.route("**/js/pc/cars.js", r => r.fulfill({ contentType: "text/javascript", body: more })));
    const got = () => new Set(big.files.filter(f => /\/models\/(pc\/)?\w+\.js$/.test(f) && !/grandstand|tribune/.test(f))).size, total = DETAILED.length + SPARE.length, dots = () => big.page.locator(".dots button:visible").count();
    ok(got() === 1 && await big.page.evaluate(() => __game.CARS.length) === total, `with ${total} cars the menu opens after loading one of them`);
    ok(await dots() === Math.min(7, total), "the menu shows at most seven dots");
    await big.page.click('[data-act="prev"]'); await big.page.waitForFunction(() => __game.settings.car !== __game.CARS[0].id); await big.page.waitForTimeout(1500);
    ok(got() === 2 && await dots() === Math.min(7, total) && await big.page.locator('.dots [aria-current="true"]:visible').count() === 1, "the last car loads when it is chosen"); await big.page.screenshot({ path: path.join(OUT, "pc-many-menu.png") });
    await big.page.click('[data-act="go"]'); await big.page.waitForFunction(() => __game.race?.phase === "racing", null, { timeout: 90000 });
    ok(got() <= 7 && await big.page.evaluate(() => __game.race.cars.length === 6 && __game.race.player.id === __game.CARS.at(-1).id) && await big.page.locator(".board li").count() === 6, `a race has six of the ${total} cars and loads only those`);
    ok(await big.page.evaluate(() => { const g = document.querySelector("#view").getContext("webgl2"); __game.renderer.setRenderTarget(null); return g.getError() === 0; }) && !big.errors.length, ["drawn on Ultra without errors", ...big.errors].join("\n  found: ")); await big.page.screenshot({ path: path.join(OUT, "pc-many-race.png") });
    await big.ctx.close();
    console.log("all passed");
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e); process.exit(1); });
