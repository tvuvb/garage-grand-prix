// Builds, serves dist/offline, loads once, cuts the network and reloads. Then checks an update replaces the old version cleanly.
// By default it builds a stand-in game (the stub page); --real builds the actual game.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), fs = require("fs"), os = require("os"), assert = require("assert");
const { execFileSync } = require("child_process");
const ROOT = path.resolve(__dirname, "../.."), REAL = process.argv.includes("--real");

(async () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "ggp-")), src = path.join(tmp, "src"), dist = path.join(tmp, "dist");
  if (!REAL) {
    for (const d of ["js", "css", "data", "vendor", "garage"]) fs.cpSync(path.join(ROOT, d), path.join(src, d), { recursive: true });
    fs.writeFileSync(path.join(src, "js/stub.js"), fs.readFileSync(path.join(__dirname, "stub.js"), "utf8").replaceAll("../../js/", "./").replaceAll("../../data/", "../data/"));
    fs.writeFileSync(path.join(src, "index.html"), fs.readFileSync(path.join(__dirname, "stub.html"), "utf8").replace("../../css", "css").replace('src="stub.js"', 'src="js/stub.js"'));
  }
  const build = () => execFileSync("node", [path.join(ROOT, "tools/build.mjs"), "--src", REAL ? ROOT : src, "--out", dist], { encoding: "utf8" });
  console.log(build());
  assert(!fs.existsSync(path.join(dist, "online/sw.js")) && !fs.existsSync(path.join(dist, "online/manifest.webmanifest")));
  // Hold a file only the worker needs, then fail it once. The garage must still be usable.
  let pending, broken = false;
  const server = await serve(path.join(dist, "offline"), (req, res) => {
    if (broken && req.url === "/data/LGPL-3.0.txt") { res.writeHead(503).end(); return true; }
    if (pending || req.url !== "/data/LGPL-3.0.txt") return false;
    pending = res;
    return true;
  });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), errors = [];
  let page = await ctx.newPage(); page.on("pageerror", e => errors.push(e.message));
  const started = () => page.waitForFunction(real => real ? window.__game?.mode === "menu" : !!window.T, REAL, { timeout: 90000 });
  const version = () => page.evaluate(async () => (await caches.keys()).filter(k => k.startsWith("ggp-")));
  await page.goto(server.url); await started();
  if (!REAL) await page.evaluate(() => T.menu());
  const status = page.locator(".stage .offline span"), retry = page.locator(".stage .offline button");
  await page.waitForFunction(async () => !!(await navigator.serviceWorker.getRegistration())?.installing);
  await status.waitFor({ state: "visible" });
  assert.strictEqual(await status.innerText(), "Saving for offline play…");
  assert(await page.locator('.menu [data-act="go"]').isEnabled());
  for (let i = 0; !pending && i < 100; i++) await page.waitForTimeout(50);
  assert(pending, "expected an outstanding cache request");
  pending.writeHead(503).end();
  await retry.waitFor({ state: "visible" });
  assert.strictEqual(await status.innerText(), "Offline copy not saved");
  assert(!await page.evaluate(() => !!navigator.serviceWorker.controller));
  await retry.tap();
  const says = text => page.waitForFunction(text => document.querySelector(".stage .offline span")?.textContent === text, text);
  const ready = () => says("Ready offline"), menu = () => REAL || page.evaluate(() => T.menu());
  const wipe = () => page.evaluate(async () => { for (const key of await caches.keys()) await caches.delete(key); });
  await ready();
  assert(await retry.isHidden());
  console.log("ok  first install stays pending, reports failure and retries from the garage");
  const first = await version(); assert.strictEqual(first.length, 1); console.log("ok  installed " + first);
  const count = () => page.evaluate(async () => (await (await caches.open((await caches.keys())[0])).keys()).length), all = await count();
  await (await ctx.newCDPSession(page)).send("Page.reload", { ignoreCache: true }); await page.waitForTimeout(500); await started(); await ready();
  console.log("ok  a forced refresh still ends on Ready offline");
  // The phone cleared the files but kept the worker: never claim to be ready, and put them back.
  broken = true; await wipe(); await page.reload(); await started(); await menu(); await says("Offline copy not saved");
  assert(!await page.locator(".stage .offline.ready").count());
  broken = false; await retry.tap(); await ready(); assert.strictEqual(await count(), all);
  await wipe(); await page.reload(); await started(); await ready(); assert.strictEqual(await count(), all);
  console.log(`ok  cleared files are noticed and saved again (${all})`);
  await ctx.setOffline(true); server.close(); await page.reload(); await started(); await ready(); console.log("ok  starts with no network");
  await page.screenshot({ path: path.join(__dirname, "shots", REAL ? "16-offline-real.png" : "15-offline-stub.png") });
  assert(!errors.length, errors.join());

  if (!REAL) {                                                              // update: old version stays until the app is closed
    await ctx.setOffline(false);
    fs.appendFileSync(path.join(src, "css/style.css"), "\n:root { --updated: 1; }\n"); build();
    const port = new URL(server.url).port;
    const http = require("http"), again = http.createServer((q, r) => { let p = path.join(dist, "offline", q.url.split("?")[0]); if (p.endsWith("/")) p += "index.html";
      fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); return r.end(); } const ext = path.extname(p); r.writeHead(200, { "content-type": ext === ".js" ? "text/javascript" : ext === ".css" ? "text/css" : ext === ".html" ? "text/html" : "application/octet-stream" }); r.end(d); }); }).listen(+port, "127.0.0.1");
    const seen = () => page.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue("--updated").trim());
    await page.reload(); await started();
    await page.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); });
    await page.waitForFunction(async () => !!(await navigator.serviceWorker.getRegistration()).waiting);
    await page.reload(); await started(); assert.strictEqual(await seen(), ""); console.log("ok  new version waits; open app keeps the old files");
    await page.close(); await new Promise(r => setTimeout(r, 1500));
    page = await ctx.newPage(); await page.goto(server.url); await started();
    await page.waitForFunction(async () => (await caches.keys()).length === 1);
    assert.strictEqual(await seen(), "1"); const now = await version(); assert(now[0] !== first[0]); console.log("ok  next launch uses the new version and drops the old cache " + now);
    // Files cleared just as another version comes out: the old worker must not save the new files as its own.
    await ready(); fs.appendFileSync(path.join(src, "css/style.css"), "\n:root { --updated: 2; }\n"); build();
    await wipe(); await page.reload(); await started(); await says("Offline copy not saved");
    await page.waitForFunction(async () => !!(await navigator.serviceWorker.getRegistration()).waiting);
    await page.close(); await new Promise(r => setTimeout(r, 1500));
    page = await ctx.newPage(); page.on("pageerror", e => errors.push(e.message)); await page.goto(server.url); await started(); await ready();
    assert.strictEqual(await seen(), "2"); assert.strictEqual(await count(), all); assert(!errors.length, errors.join());
    console.log("ok  two versions are never mixed");
    again.close();
  }
  if (REAL) {                                                               // a computer on a slow connection: its cars arrive long after the page
    const slow = await serve(path.join(dist, "offline"), (req, res) => { if (req.url !== "/js/pc/cars.js") return false; setTimeout(() => fs.readFile(path.join(dist, "offline/js/pc/cars.js"), (e, d) => res.writeHead(200, { "content-type": "text/javascript" }).end(d)), 1500); return true; });
    const pc = await browser.newContext({ viewport: { width: 640, height: 360 } }); page = await pc.newPage(); page.on("pageerror", e => errors.push(e.message));
    await page.goto(slow.url); await started(); await ready();
    await pc.setOffline(true); slow.close(); await page.reload(); await started(); await ready();
    await page.click('[data-class="sport"]'); await page.waitForFunction(async () => (await import("/js/carmodel.js")).hasModels([__game.settings.car]));
    assert(await page.evaluate(() => __game.CARS.length > 5)); assert(!errors.length, errors.join()); console.log("ok  a computer saves its own cars too, even when they load late, and starts with no network");
  }
  await browser.close(); fs.rmSync(tmp, { recursive: true, force: true });
  console.log("offline checks passed");
})().catch(e => { console.error(e.message); process.exit(1); });
