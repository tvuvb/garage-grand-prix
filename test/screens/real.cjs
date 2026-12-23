// Smoke test of the real game (needs every module): menu, start, drive a few seconds, pause, quit, with screenshots.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");
(async () => {
  const server = await serve(ROOT), browser = await chromium.launch(), errors = [];
  for (const [w, h] of [[844, 390], [390, 844]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: true, isMobile: true }), page = await ctx.newPage();
    page.on("pageerror", e => errors.push(e.message)); page.on("console", m => m.type() === "error" && errors.push(m.text()));
    await page.addInitScript(() => localStorage.setItem("garage-gp", JSON.stringify({ quality: 0 }))); await page.goto(server.url); console.log("loading"); await page.waitForFunction(() => window.__game?.mode === "menu", null, { timeout: 90000 });
    await page.waitForTimeout(1500); await page.screenshot({ path: `${OUT}/real-menu-${w}x${h}.png` });
    await page.locator('[data-act="go"]').tap(); await page.locator(".coach .go").tap(); console.log("started", await page.evaluate(() => [__game.mode, __game.race?.phase]));
    await page.waitForFunction(() => window.__game.race?.phase === "racing", null, { timeout: 240000 }); await page.waitForTimeout(4000);
    await page.screenshot({ path: `${OUT}/real-race-${w}x${h}.png` });
    console.log(w, h, await page.evaluate(() => ({ speed: __game.race.player.speed.toFixed(1), audio: !!document.querySelector(".ctl") })));
    await page.locator('[data-k="pause"]').tap(); await page.locator('.pause [data-act="quit"]').tap();
    console.log("back to", await page.evaluate(() => __game.mode)); await ctx.close();
  }
  await browser.close(); server.close();
  console.log(errors.length ? "errors:\n" + errors.join("\n") : "no errors");
})().catch(e => { console.error(e.message); process.exit(1); });
