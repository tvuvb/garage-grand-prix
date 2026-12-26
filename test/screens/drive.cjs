// Drives the finished Home Screen build with real touches, on three tracks: menu, Go, throttle, brake, pause, quit.
// Fails if the car doesn't pull away, or on any page error, console error or missing file. Speeds are judged in race time, so a slow computer is fine.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), fs = require("fs"), os = require("os"), assert = require("assert");
const { execFileSync } = require("child_process");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");

async function drive(browser, url, { track, version, width, height }) {
  const upright = height > width, chosen = version || track, name = `${chosen} ${upright ? "upright" : "sideways"}`, errors = [];
  const ok = (pass, what) => { assert(pass, `${name}: ${what}`); console.log(`ok  ${name}: ${what}`); };
  const ctx = await browser.newContext({ viewport: { width, height }, hasTouch: true, isMobile: true }), page = await ctx.newPage();
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => m.type() === "error" && errors.push(m.text()));
  page.on("response", r => r.status() >= 400 && errors.push(`${r.status()} ${r.url()}`));
  page.on("requestfailed", r => errors.push(`${r.failure()?.errorText} ${r.url()}`));
  try {
    await page.addInitScript(() => localStorage.setItem("garage-gp", JSON.stringify({ quality: 0 })));      // light graphics: there is no graphics card here
    await page.goto(url);
    await page.waitForFunction(() => window.__game?.mode === "menu", null, { timeout: 90000 });
    await page.locator(`[data-seg="set:track"] [data-v="${track}"]`).tap();
    ok(await page.locator(`.version[data-of="${track}"]`).isVisible() === !!version && await page.locator(".version:visible").count() === (version ? 1 : 0), version ? "a second choice appears for its two versions" : "no choice of versions");
    if (version) await page.locator(`.version [data-v="${version}"]`).tap();
    await page.locator('[data-act="go"]').tap();
    await page.locator(".coach .go").tap();

    const car = () => page.evaluate(() => { const r = __game.race, c = r.player; return { time: r.time, speed: c.speed, throttle: c.throttle, brake: c.brake, dist: c.sim.dist, track: __game.track.id }; });
    const racing = seconds => page.waitForFunction(t => __game.race?.phase === "racing" && __game.race.time >= t, seconds, { timeout: 120000 });
    await racing(0.5);
    const grid = await car();
    ok(grid.track === chosen, "the chosen track is loaded");
    ok(Math.abs(grid.speed) < 0.5, "the car waits until the throttle is pressed");

    // A thumb on a pedal, sliding toward the game's top. On an upright phone the game is turned, so that is the phone's right.
    const cdp = await ctx.newCDPSession(page), touch = (type, p) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: p ? [{ id: 1, ...p }] : [] });
    const slide = async (pedal, px) => {
      const b = await page.locator(`.ctl:not(.ghost) .pad.${pedal}`).boundingBox(), x = b.x + b.width / 2, y = b.y + b.height / 2;
      await touch("touchStart", { x, y });
      for (let i = 1; i <= 4; i++) await touch("touchMove", upright ? { x: x + px * i / 4, y } : { x, y: y - px * i / 4 });
    };
    await slide("gas", 70); await racing(grid.time + 3);
    const fast = await car();
    ok(fast.throttle > 0.95, "sliding up on Throttle gives full power");
    ok(fast.speed > 15 && fast.dist - grid.dist > 20, `and the car pulls away (${Math.round(fast.speed * 3.6)} km/h)`);
    const drawn = await page.evaluate(() => { const r = __game.renderer.info.render; return { calls: r.calls, triangles: r.triangles }; });
    const help = await page.evaluate(() => { const g = document.querySelector(".gaps"); return { line: !!__game.line?.mesh.visible, gaps: !g.hidden && [...g.children].some(p => !p.hidden && /\d\.\d$/.test(p.textContent)) }; });
    ok(help.line, "the racing line is on the road");
    ok(help.gaps, "the gap to the nearest car is shown in seconds");
    ok(drawn.calls > 10 && drawn.triangles > 10000, `the race is drawn (${drawn.triangles} triangles)`);
    fs.mkdirSync(OUT, { recursive: true }); await page.screenshot({ path: path.join(OUT, `drive-${chosen}.png`) });

    await touch("touchEnd"); await slide("brake", 70);
    const before = await car(); await racing(before.time + 0.8);                 // it was still speeding up during the screenshot
    const slow = await car(); await touch("touchEnd");
    ok(slow.throttle < 0.05 && slow.speed < before.speed - 5, `Brake slows it down (${Math.round(before.speed * 3.6)} to ${Math.round(slow.speed * 3.6)} km/h)`);

    await page.locator('[data-k="pause"]').tap(); await page.locator('.pause [data-act="quit"]').tap();
    await page.waitForFunction(() => __game.mode === "menu" && !__game.race);
    ok(true, "pause and quit go back to the garage");
  } catch (e) {
    if (errors.length) e.message += `\nThe page reported:\n${errors.join("\n")}`;
    throw e;
  }
  ok(!errors.length, ["no page errors, console errors or missing files", ...errors].join("\n  found: "));
  await ctx.close();
}

(async () => {
  const dist = fs.mkdtempSync(path.join(os.tmpdir(), "ggp-drive-")); let server, browser;
  try {
    execFileSync("node", [path.join(ROOT, "tools/build.mjs"), "--src", ROOT, "--out", dist]);
    server = await serve(path.join(dist, "offline")); browser = await chromium.launch();
    await drive(browser, server.url, { track: "monza", width: 844, height: 390 });
    await drive(browser, server.url, { track: "budapest", width: 390, height: 844 });
    await drive(browser, server.url, { track: "lemans", version: "lemans-straight", width: 667, height: 375 });
    console.log("all passed");
  } finally { await browser?.close(); server?.close(); fs.rmSync(dist, { recursive: true, force: true }); }
})().catch(e => { console.error(e); process.exit(1); });
