// Plays a whole cup in the real game: plan, three races driven by the computer, points table, closing the game halfway, and the end.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), assert = require("node:assert/strict");
const ok = (pass, what) => { assert(pass, what); console.log("ok  " + what); };

(async () => {
  const server = await serve(path.resolve(__dirname, "../..")), browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true }), errors = [];
    page.on("pageerror", e => errors.push(e.message)); page.on("console", m => m.type() === "error" && errors.push(m.text()));
    await page.addInitScript(() => { if (!localStorage.getItem("garage-gp")) { localStorage.setItem("garage-gp", JSON.stringify({ quality: 0, car: "gt3rs", track: "budapest" })); localStorage.setItem("garage-gp-menu", JSON.stringify({ coached3: true, laps: 1, difficulty: 2 })); } });
    const open = async () => { await page.goto(server.url); await page.waitForFunction(() => window.__game?.mode === "menu", null, { timeout: 90000 }); };
    const text = s => page.locator(s).innerText(), saved = () => page.evaluate(() => JSON.parse(localStorage.getItem("garage-gp-cup")));
    const racing = track => page.waitForFunction(t => __game.mode === "race" && __game.track.id === t, track, { timeout: 90000 });
    // The computer drives the player's car through the game's own loop, many steps at a time and without drawing.
    const drive = async () => {
      await page.evaluate(async () => {
        const { createDriver, driveAI } = await import("./js/ai.js"), r = __game.race, D = createDriver(r.player, r.track, Math.random, { pace: .9, throttle: 1, err: 0, spread: 0 }), step = r.step;
        r.step = dt => step(dt, driveAI(D, r.cars, dt, { go: r.phase === "racing" })); window.paint ||= __game.renderer.render; __game.renderer.render = () => {};
        window.hurry = setInterval(() => { for (let i = 0; i < 40 && __game.mode === "race"; i++) __game.tick(1 / 30); }, 0);
      });
      await page.waitForFunction(() => __game.mode === "results", null, { timeout: 90000 });
      await page.evaluate(() => { clearInterval(window.hurry); __game.renderer.render = window.paint; });
    };
    const table = () => page.evaluate(() => [...document.querySelectorAll(".cup tbody tr")].map(r => ({ me: r.className === "me", name: r.children[1].firstChild.nextSibling.textContent, each: [...r.children].slice(2, 5).map(c => c.textContent), total: +r.lastChild.textContent })));

    await open(); ok(await text(".tocup") === "Cup", "the garage has a Cup button");
    await page.tap('[data-act="cup"]'); const plan = await text(".cup .plan"); ok(/Monza[\s\S]*1 lap[\s\S]*Budapest[\s\S]*1 lap[\s\S]*Le Mans[\s\S]*1 lap/.test(plan) && /911 GT3 RS/.test(await text(".cup .sub")), "the plan names the car, the three races and their laps");
    await page.tap('[data-act="cupgo"]'); await racing("monza");
    const first = await saved(), grid = await page.evaluate(() => ({ ids: __game.race.cars.map(c => c.id).sort(), laps: __game.race.laps, level: __game.race.difficulty }));
    ok(first.car === "gt3rs" && first.places.length === 0 && grid.laps === 1 && grid.level === 2 && grid.ids.join() === [...first.field].sort().join(), "the first race is Monza, with the cup's cars, laps and difficulty");

    // leaving a race before the end doesn't count it
    await page.evaluate(() => { const r = __game.renderer, paint = r.render; r.render = () => {}; for (let i = 0; i < 400; i++) __game.tick(1 / 30); r.render = paint; }); await page.tap('[data-k="pause"]'); await page.tap('.pause [data-act="quit"]');
    ok((await saved()).places.length === 0 && await text(".tocup") === "Cup 1/3", "leaving a race early doesn't count it");
    ok(await page.evaluate(() => __game.settings.track === "budapest" && __game.settings.car === "gt3rs"), "the garage keeps its own track");
    await page.tap('[data-act="cup"]'); await page.tap('[data-act="cupgo"]'); await racing("monza"); await drive();

    const got = await page.evaluate(() => [...document.querySelectorAll('.results:not(.cup) tbody tr')].map(r => r.lastChild.textContent).join());
    ok(got === "+25,+18,+15,+12,+10" && await text('.results:not(.cup) .go') === "Points table", "the results show the points each car won");
    await page.tap('.results:not(.cup) .go'); let t = await table();
    ok(t.length === 5 && t[0].total === 25 && t.filter(r => r.me).length === 1 && t.every(r => r.each[1] === "–"), "the table counts the first race");

    // close the game and come back: car, rivals and points are kept, whatever is chosen in the garage meanwhile
    await open(); ok(await text(".tocup") === "Cup 2/3", "after closing the game the cup goes on with race 2");
    await page.tap('[data-car="0"]'); await page.tap('[data-act="cup"]'); assert.deepEqual(await table(), t);
    await page.tap('[data-act="cupnew"]'); ok(await text('[data-act="cupnew"]') === "Tap again to erase" && (await table()).length === 5, "Start over asks first");
    await page.tap('.cup [data-act="quit"]'); await page.tap('[data-act="cup"]');
    ok(await text(".cup .go") === "Race 2: Budapest", "and the table is the same"); await page.tap('[data-act="cupgo"]'); await racing("budapest");
    ok(await page.evaluate(() => __game.race.player.id) === "gt3rs" && await page.evaluate(() => __game.race.cars.map(c => c.id).sort().join()) === grid.ids.join(), "the same car and the same rivals");
    await drive(); await page.tap('.results:not(.cup) .go'); await page.tap('[data-act="cupgo"]'); await racing("lemans"); await drive(); await page.tap('.results:not(.cup) .go');

    t = await table(); const title = await text(".cup h2"), me = t.findIndex(r => r.me);
    ok(t.every(r => r.each.reduce((a, b) => a + +b, 0) === r.total) && t.every((r, i) => !i || r.total <= t[i - 1].total) && t.reduce((a, r) => a + r.total, 0) === 240, "three races add up: " + t.map(r => r.total).join(" "));
    ok(me === 0 ? title === "You won the cup" : new RegExp(`^You finished ${me + 1}.. in the cup$`).test(title), `the end says so: ${title}`);
    await page.tap('.cup [data-act="quit"]'); ok(await text(".tocup") === "Cup", "back in the garage");
    await page.tap('[data-act="cup"]'); ok(await text(".cup h2") === title, "the finished table can be seen again"); await page.tap('[data-act="cupgo"]'); ok(await text(".cup .go") === "Start the cup", "and a new cup can be planned");
    ok((await saved()).places.length === 3, "the old one is kept until the new one starts");
    ok(await page.evaluate(() => localStorage.getItem("garage-gp-best")) === null, "a cup leaves the time trial records alone");
    assert.deepEqual(errors, []); console.log("all passed");
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e); process.exit(1); });
