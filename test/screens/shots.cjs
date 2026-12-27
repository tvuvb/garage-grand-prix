// Screenshots of every screen at several sizes, with checks for overflow and off-screen controls.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");
const SIZES = [[844, 390, "0px 47px 21px 47px"], [390, 844, "47px 0px 34px 0px"], [667, 375], [932, 430, "0px 59px 21px 59px"], [1440, 900], [568, 320], [375, 667], [700, 390]];   // upright touch sizes are turned; safe areas are the phone's own

(async () => {
  const server = await serve(ROOT), browser = await chromium.launch(), problems = [];
  for (const [w, h, safe] of SIZES) {
    const touch = w < 1200, ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch });
    const page = await ctx.newPage();
    page.on("pageerror", e => problems.push(`${w}x${h} error: ${e.message}`)); page.on("console", m => m.type() === "error" && problems.push(`${w}x${h} console: ${m.text()}`));
    await page.goto(server.url + "test/screens/stub.html"); await page.waitForFunction(() => window.T);
    if (safe) await page.evaluate(v => { const [t, r, b, l] = v.split(" "); for (const [k, x] of Object.entries({ t, r, b, l })) document.documentElement.style.setProperty("--phone-" + k, x); }, safe);
    const shot = async name => {
      await page.waitForTimeout(420);
      await page.screenshot({ path: `${OUT}/${name}-${w}x${h}.png` });
      const bad = await page.evaluate(() => {
        const out = [], W = innerWidth, H = innerHeight;
        if (document.documentElement.scrollWidth > W || document.documentElement.scrollHeight > H) out.push("page scrolls");
        const seen = e => e.checkVisibility({ checkOpacity: true, visibilityProperty: true });
        const boxes = [...document.querySelectorAll("button, input, .pad, .hud, .card, .setup, .panel, .tip, h2, .facts dd")].filter(seen).map(e => [e, e.getBoundingClientRect()]).filter(([, r]) => r.width);
        for (const [e, r] of boxes) {
          const name = e.tagName + "." + e.className + " " + (e.dataset.act || e.dataset.k || e.textContent.trim().slice(0, 20));
          if (r.left < -0.5 || r.top < -0.5 || r.right > W + 0.5 || r.bottom > H + 0.5) out.push("off screen: " + name);
          if ((e.tagName === "BUTTON") && !e.closest(".dots") && (r.width < 43.5 || r.height < 43.5)) out.push(`small target ${r.width.toFixed()}x${r.height.toFixed()}: ${name}`);
          if (e.matches(".card, .panel, .setup, .facts dd") && (e.scrollHeight > e.clientHeight + 2 || e.scrollWidth > e.clientWidth + 2) && e.clientHeight) out.push("clipped: " + name + ` ${e.scrollWidth}/${e.clientWidth} ${e.scrollHeight}/${e.clientHeight}`);
        }
        const groups = [".card", ".setup", ".stage header", ".arrow.prev", ".arrow.next", ".dots", ".record", ".tl", ".map", ".dash", ".keys", ".pad.brake", ".pad.drift", ".pad.gas", ".tip.steer", ".tip.brake", ".coach .go"]
          .flatMap(s => [...document.querySelectorAll(s)].filter(e => seen(e) && (document.querySelector(".coach").hidden || e.closest(".coach")) && !(e.closest(".ghost") && document.querySelector(".coach").hidden) && !(document.body.dataset.screen === "settings") ).map(e => [s, e.getBoundingClientRect()])).filter(([, r]) => r.width);
        for (let i = 0; i < groups.length; i++) for (let j = i + 1; j < groups.length; j++) {
          const [a, p] = groups[i], [b, q] = groups[j], x = Math.min(p.right, q.right) - Math.max(p.left, q.left), y = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
          if (a !== b && x > 1 && y > 1) out.push(`overlap ${a} / ${b} by ${x.toFixed()}x${y.toFixed()}`);
        }
        return out;
      });
      bad.forEach(b => problems.push(`${w}x${h} ${name}: ${b}`));
    };
    await shot("01-loading");
    await page.evaluate(() => T.menu()); await shot("02-menu");
    await page.evaluate(() => { document.querySelector('[data-car="3"]').click(); document.querySelector('[data-v="trial"]').click(); }); await shot("03-menu-trial");
    await page.evaluate(() => { document.querySelector('[data-v="lemans"]').click(); document.querySelector('[data-v="lemans-straight"]').click(); document.querySelector('[data-car="0"]').click(); document.querySelector('[data-v="race"]').click(); }); await shot("03-menu-lemans");
    const ids = ["one1", "gt3rs", "amggt", "murcielago", "p1gtr"], places = [ids, [...ids].reverse(), [ids[3], ...ids.filter(i => i !== "murcielago")]];
    await page.evaluate(() => document.querySelector('[data-act="cup"]').click()); await shot("03-cup-plan");
    for (const n of [1, 3]) { await page.evaluate(c => { window.CUP = c; T.ui.show("cup"); }, { v: 1, car: "one1", difficulty: 1, laps: 3, field: ids, places: places.slice(0, n) }); await shot("03-cup-" + n); }
    await page.evaluate(() => { CUP.places.pop(); T.ui.show("menu"); }); await shot("03-menu-cup"); await page.evaluate(() => { window.CUP = null; T.ui.show("menu"); });
    await page.evaluate(() => { document.querySelector('[data-v="monza"]').click(); document.querySelector('[data-car="3"]').click(); document.querySelector('[data-v="trial"]').click(); });
    for (const i of [1, 2, 4]) { await page.evaluate(n => document.querySelector(`[data-car="${n}"]`).click(), i); await shot("03-car" + i); }
    await page.evaluate(() => { document.querySelector('[data-v="race"]').click(); document.querySelector('[data-car="0"]').click(); document.querySelector('[data-act="settings"]').click(); }); await shot("04-settings");
    await page.evaluate(() => { document.querySelector('[data-act="done"]').click(); document.querySelector('[data-act="go"]').click(); });
    if (touch) { await shot("05-coach"); await page.evaluate(() => document.querySelector(".coach .go").click()); }
    await page.evaluate(() => { T.race.countdown = 1.4; T.ui.frame(T.race, 0.016); }); await shot("06-countdown");
    await page.evaluate(() => { T.drive(); T.ui.flash("Final lap", "final"); }); await shot("07-race");
    await page.evaluate(() => { T.drive({ wrongWay: true, speed: 12, gear: 2, rpm: .3, draft: 0 }); T.ui.flash("", "final"); }); await shot("08-wrongway");
    await page.evaluate(() => { T.drive(); T.ui.flash("Best lap", "best"); T.ui.flash("", "wrongway"); document.querySelector('[data-k="pause"]').dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, pointerId: 9, pointerType: "touch" })); }); await shot("09-pause");
    await page.evaluate(() => { T.on.start({ carId: "one1", mode: "trial", laps: 999 }); T.drive({ bestLap: 103.21 }); T.ui.flash("Silver medal", "medal silver"); }); await shot("09-trial");
    await page.evaluate(() => T.results()); await shot("10-results");
    await ctx.close();
  }
  await browser.close(); server.close();
  console.log(problems.length ? problems.join("\n") : "No problems found.");
})();
