// Touch, keyboard and pad behaviour with real simultaneous pointers (CDP): analog pedals, the automatic-throttle and right-side
// layouts, saved-settings upgrade, and an upright phone where the whole game is turned and every touch is in physical coordinates.
const { chromium } = require("playwright"), serve = require("./server.cjs"), path = require("path"), assert = require("assert");
const ROOT = path.resolve(__dirname, "../.."), OUT = path.join(__dirname, "shots");
let passed = 0; const check = (ok, what) => { assert(ok, what); passed++; console.log("ok  " + what); };

// An upright phone: the game is turned 90 degrees clockwise. Everything below is in the phone's own (physical) coordinates,
// so "right" in the game is DOWN the phone, "up" in the game is toward the phone's RIGHT, and the game's bottom is its left edge.
async function upright(browser, server, errors) {
  const W = 390, H = 844, ctx = await browser.newContext({ viewport: { width: W, height: H }, hasTouch: true, isMobile: true });
  const page = await ctx.newPage(); page.on("pageerror", e => errors.push(e.message));
  await page.goto(server.url + "test/screens/stub.html"); await page.waitForFunction(() => window.T);
  const cdp = await ctx.newCDPSession(page), fingers = new Map();
  const send = type => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: [...fingers].map(([id, p]) => ({ id, ...p })) });
  const down = async (id, x, y) => { fingers.set(id, { x, y }); await send("touchStart"); };
  const move = async (id, x, y) => { fingers.set(id, { x, y }); await send("touchMove"); };
  const up = async id => { const p = fingers.get(id); fingers.delete(id); await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: fingers.size ? [{ id, ...p }] : [] }); };
  const read = (dt = 1) => page.evaluate(d => ({ ...T.input.read(d, 30) }), dt);
  const log = () => page.evaluate(() => T.log.splice(0));
  const box = async sel => { const r = await page.locator(sel).boundingBox(); return { ...r, cx: r.x + r.width / 2, cy: r.y + r.height / 2 }; };
  const tap = async sel => { const r = await box(sel); await down(7, r.cx, r.cy); await up(7); await page.waitForTimeout(60); };
  const turnedNow = () => page.evaluate(() => { const v = document.getElementById("view"); return { turned: document.documentElement.classList.contains("turned"), w: v.clientWidth, h: v.clientHeight, land: document.querySelector(".gp").classList.contains("land"), scroll: document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight }; });

  check(await page.locator(".loading .turn").isVisible(), "upright: loading asks to turn the phone");
  await page.evaluate(() => T.menu()); await log(); await page.waitForTimeout(100);
  let t = await turnedNow(); check(t.turned && t.w === H && t.h === W && t.land && t.scroll, `upright touch screen: the game is turned and laid out ${t.w}x${t.h}`);
  const title = await box(".stage h1"); check(title.x + title.width > W - 20 && title.height > title.width, "its top is at the phone's right edge");

  await down(1, 190, 300); await move(1, 195, 180); await up(1); check((await log()).includes("select:gt3rs"), "upright: swiping the game's left (up the phone) picks the next car");
  await down(1, 190, 180); await move(1, 195, 300); await up(1); check((await log()).includes("select:one1"), "and the other way goes back");
  await down(1, 300, 250); await move(1, 180, 252); await up(1); check(!(await log()).some(x => x.startsWith("select:")), "a swipe across the phone (the game's up and down) does nothing");

  await down(7, 30, 420); await up(7);                                       // headless Chrome swallows the first tap after a flick, turned or not
  await tap('.menu [data-act="settings"]'); check(await page.locator(".sheet .panel").isVisible(), "upright: settings opens");
  const slider = await box("[data-range]"); check(slider.height > slider.width, "the volume slider lies along the phone");
  await down(1, slider.cx, slider.cy); await move(1, slider.cx, slider.y + slider.height - 2); await up(1);
  let v = await page.evaluate(() => T.settings.sound); check(v >= 0.95, `dragging to its right end turns the volume up (${v})`);
  await down(1, slider.cx, slider.cy); await move(1, slider.cx, slider.y + 2); await up(1);
  v = await page.evaluate(() => T.settings.sound); check(v <= 0.05, `and to its left end down (${v})`);
  await down(1, slider.cx, slider.y + slider.height * 0.75); await up(1); v = await page.evaluate(() => T.settings.sound); check(v > 0.6 && v < 0.9, `a tap sets it there (${v})`);
  // a small phone: the settings don't fit, and a finger moving toward the game's top (the phone's right) scrolls them
  await page.setViewportSize({ width: 320, height: 568 }); await page.waitForTimeout(150);
  const panel = await box(".sheet .panel"), before = await page.evaluate(() => JSON.stringify(T.settings));
  const scrolled = () => page.evaluate(() => document.querySelector(".sheet .panel").scrollTop);
  const px = panel.x + 40, py = panel.y + 30;
  await down(1, px, py); for (let i = 1; i <= 8; i++) await move(1, px + i * 10, py); await up(1);
  check(await scrolled() > 10 && await page.evaluate(() => JSON.stringify(T.settings)) === before, `upright small phone: settings scroll (${await scrolled()} px) without changing anything`);
  await down(1, px + 80, py); for (let i = 1; i <= 8; i++) await move(1, px + 80 - i * 10, py); await up(1);
  check(await scrolled() === 0, "and scroll back");
  await down(7, 10, 560); await up(7);                                         // the swallowed tap again
  await page.setViewportSize({ width: W, height: H }); await page.waitForTimeout(150);

  await tap('.sheet [data-act="done"]'); await tap('[data-act="go"]'); check(await page.locator(".coach").isVisible(), "upright: the guide");
  await tap(".coach .go"); check((await log()).some(x => x.startsWith("start:")), "and the race starts"); await page.evaluate(() => { T.drive(); T.settings.driftButton = true; T.input.setSettings(T.settings); });

  const gas = await box(".ctl:not(.ghost) .pad.gas"), brake = await box(".ctl:not(.ghost) .pad.brake"), drift = await box(".ctl:not(.ghost) .pad.drift");
  check(gas.width === 134 && gas.height === 92 && gas.cy > brake.cy && brake.cy > H / 2 && drift.cx > brake.cx, "upright: pedals are turned with the game, throttle at its right edge");
  // steering thumb on the game's left half (top of the phone)
  await down(1, 140, 200); await move(1, 140, 235); let c = await read(1 / 60); check(c.steer > 0.3 && c.steer < 0.5, `upright: sliding down the phone steers right (${c.steer.toFixed(2)})`);
  await move(1, 260, 235); c = await read(1 / 60); check(c.steer > 0.3 && c.steer < 0.5, "sliding across the phone does not steer");
  await move(1, 140, 100); c = await read(1 / 60); check(c.steer === -1, "and up the phone steers left");
  const stick = await page.evaluate(() => { const r = document.querySelector(".stick i").getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
  check(Math.abs(stick[0] - 140) < 2 && Math.abs(stick[1] - 100) < 2, "the knob is drawn under the thumb");
  // the game's "up" is toward the phone's right edge
  await down(2, gas.cx - 20, gas.cy); c = await read(); check(c.throttle === 0 && c.brake === 0 && c.steer === -1, "upright: a press starts at zero");
  await move(2, gas.cx + 8, gas.cy); c = await read(); check(Math.abs(c.throttle - 0.5) < 0.02, `sliding up adds throttle (${c.throttle.toFixed(2)})`);
  await move(2, gas.cx + 36, gas.cy); c = await read(); check(c.throttle === 1, "to full");
  await move(2, gas.cx + 36, brake.cy); c = await read(); check(c.throttle === 0 && c.brake === 0, "upright: a sideways swap starts the brake at zero");
  await move(2, gas.cx + 64, brake.cy); c = await read(); check(Math.abs(c.brake - 0.5) < 0.02, "and sliding up brakes");
  await up(2); await read(); await down(2, gas.cx, gas.cy); await move(2, gas.cx + 56, gas.cy); await move(2, drift.cx, drift.cy); c = await read(); check(c.throttle === 1 && c.handbrake === 1, "upright: throttle onto drift");
  await up(2); c = await read(); check(c.throttle === 0 && c.handbrake === 0, "lifted");
  await up(1);

  await log(); await tap('[data-k="camera"]'); await tap('[data-k="reset"]'); let l = await log(); check(l.includes("camera") && l.includes("reset"), "upright: camera and reset buttons");
  const look = await box('[data-k="look"]'); await down(1, look.cx, look.cy); c = await read(); check(c.look === 1, "look back held"); await up(1);
  await tap('[data-k="pause"]'); check(await page.locator(".pause .panel").isVisible(), "upright: pause"); await tap('.pause [data-act="resume"]'); check((await log()).includes("resume"), "and resume");

  // safe areas follow the turn: phone top = game left, phone bottom = game right
  await page.evaluate(() => { for (const [k, v] of [["t", 47], ["b", 34]]) document.documentElement.style.setProperty("--phone-" + k, v + "px"); });
  const g = await box(".ctl:not(.ghost) .pad.gas"), hint = await box(".steer-hint");
  check(Math.abs(H - (g.y + g.height) - 46) < 1 && Math.abs(hint.y - 87) < 1, "safe areas are remapped when turned");

  // turning the phone (or rotating the window) switches the turn off and drops held pedals
  await down(2, g.cx, g.cy); await move(2, g.cx + 56, g.cy); c = await read(); check(c.throttle === 1, "holding throttle");
  await page.setViewportSize({ width: H, height: W }); await page.waitForTimeout(100); c = await read(1 / 60);
  t = await turnedNow(); check(!t.turned && t.w === H && t.h === W && c.throttle === 0, "a sideways window is not turned, and held pedals are released");
  await up(2); await ctx.close();

  // a mouse user with a narrow window keeps the upright layout
  const desk = await browser.newContext({ viewport: { width: W, height: H } }), p2 = await desk.newPage(); p2.on("pageerror", e => errors.push(e.message));
  await p2.goto(server.url + "test/screens/stub.html"); await p2.waitForFunction(() => window.T); await p2.evaluate(() => T.menu());
  check(await p2.evaluate(() => !document.documentElement.classList.contains("turned") && document.getElementById("view").clientWidth === 390 && document.querySelector(".gp").classList.contains("port")), "a narrow desktop window is not turned");
  check(!(await p2.locator(".loading .turn").isVisible()), "and is not asked to turn anything");
  await desk.close();
}

(async () => {
  require("fs").mkdirSync(OUT, { recursive: true });
  const server = await serve(ROOT), browser = await chromium.launch(), errors = [];
  const ctx = await browser.newContext({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
  const page = await ctx.newPage(); page.on("pageerror", e => errors.push(e.message));
  await page.goto(server.url + "test/screens/stub.html"); await page.waitForFunction(() => window.T);
  const cdp = await ctx.newCDPSession(page), fingers = new Map();
  const send = type => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: [...fingers].map(([id, p]) => ({ id, ...p })) });
  const snap = async name => require("fs").writeFileSync(`${OUT}/${name}.png`, Buffer.from((await cdp.send("Page.captureScreenshot")).data, "base64"));
  const down = async (id, x, y) => { fingers.set(id, { x, y }); await send("touchStart"); };
  const move = async (id, x, y) => { fingers.set(id, { x, y }); await send("touchMove"); };
  const up = async id => { const p = fingers.get(id); fingers.delete(id); await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: fingers.size ? [{ id, ...p }] : [] }); };
  const read = (speed = 30, dt = 1 / 60) => page.evaluate(([s, d]) => ({ ...T.input.read(d, s) }), [speed, dt]);
  const full = () => read(30, 1);                                             // long enough for the pedal easing to arrive
  const near = (a, b, eps = 0.02) => Math.abs(a - b) <= eps;
  const fills = () => page.evaluate(() => ["gas", "brake"].map(n => +(document.querySelector(`.ctl:not(.ghost) .pad.${n} s`).style.transform.match(/[\d.]+/)?.[0] ?? 0)));
  const log = () => page.evaluate(() => T.log.splice(0));
  const mid = async sel => { const r = await page.locator(".ctl:not(.ghost) " + sel).boundingBox(); return { ...r, x: r.x + r.width / 2, y: r.y + r.height / 2 }; };

  await page.evaluate(() => T.menu()); await log();
  // menu: swipe changes car
  await down(1, 300, 200); await move(1, 180, 205); await up(1);
  check((await log()).includes("select:gt3rs"), "swiping left picks the next car");
  await page.keyboard.press("ArrowLeft");
  check((await log()).includes("select:one1"), "left arrow key picks the previous car");
  await page.locator('[data-act="go"]').tap();
  check(await page.locator(".coach").isVisible(), "first race shows the thumb guide before starting");
  const help = await page.locator(".coach").innerText();
  check(help.includes("Press, then slide up for more power. Every press starts at zero.") && help.includes("Slide across to swap pedals.") && !help.includes("Drift") && !help.includes("by itself"), "guide explains both pedals, and leaves out drift");
  await page.locator(".coach .go").tap();
  check((await log()).some(l => l.startsWith("start:") && l.includes('"laps":3')), "guide dismisses and starts a 3 lap race");
  await page.evaluate(() => T.drive());

  let c = await read(); check(c.throttle === 0 && c.brake === 0 && c.steer === 0, "no touches: no throttle, no brake, no steering");
  await down(1, 200, 250); await move(1, 235, 250); c = await read();
  check(c.steer > 0.3 && c.steer < 0.5, `half drag gives a gentle part turn (${c.steer.toFixed(2)})`);
  await move(1, 340, 250); c = await read(); check(c.steer === 1, "long drag is full right lock");
  await move(1, 305, 250); c = await read(); check(c.steer > 0.3 && c.steer < 0.6, `origin followed the thumb, so coming back bites at once (${c.steer.toFixed(2)})`);
  await move(1, 130, 250); c = await read(); check(c.steer === -1, "full left lock");
  await snap("11-steering-844x390");

  // default: no Drift button, so a thumb can slide up as far as it likes
  const g0 = await mid(".pad.gas"), b0 = await mid(".pad.brake");
  check(!(await page.locator(".ctl:not(.ghost) .pad.drift").isVisible()) && await page.evaluate(() => T.input.layout.drift === null), "no drift button by default");
  for (const [p, key] of [[g0, "throttle"], [b0, "brake"]]) {
    await down(2, p.x, p.y); let slid = 0; for (let y = p.y; y > 60; y -= 12) { await move(2, p.x, y); c = await full(); slid += c.handbrake; }
    check(c[key] === 1 && slid === 0, `sliding the ${key} all the way up never drifts`); await up(2); await full();
  }
  await down(2, (g0.x + b0.x) / 2, 390 - 177); c = await full(); check(c.handbrake === 0 && c.throttle === 0 && c.brake === 0, "nothing happens where the button used to be"); await up(2); await full();
  await page.evaluate(() => { T.settings.driftButton = true; T.input.setSettings(T.settings); });
  await up(1); await down(1, 200, 250); await move(1, 130, 250); c = await read(); check(c.steer === -1, "steering again after a settings change");
  const gas = await mid(".pad.gas"), brake = await mid(".pad.brake"), drift = await mid(".pad.drift");
  check(gas.width === 92 && gas.height === 134 && brake.width === 100 && brake.height === 134 && drift.width === 200 && drift.height === 50, "pedal sizes: throttle 92x134, brake 100x134, drift 200x50");
  check(gas.x > brake.x && brake.x > 422 && drift.x > brake.x && drift.x < gas.x && drift.y + 25 < brake.y - 67, "throttle at the outer edge, brake inward of it, drift above both");
  const bottom = gas.y + gas.height / 2, at = (p, t) => bottom - p.height * t;          // a thumb this fraction of the pedal's height up
  const press = async (id, x, y, amount) => { await down(id, x, y); if (amount) await move(id, x, y - 56 * amount); };
  for (const [name, p, key, i] of [["throttle", gas, "throttle", 0], ["brake", brake, "brake", 1]]) {
    const other = key === "brake" ? "throttle" : "brake";
    for (const t of [0.03, 0.3, 0.6, 0.97]) {
      await down(2, p.x, at(p, t)); c = await full(); check(c[key] === 0 && c[other] === 0 && c.steer === -1, `${name} pressed ${Math.round(t * 100)}% up starts at zero`);
      check((await fills())[i] === 0, "and its fill is empty");
      await move(2, p.x, at(p, t) - 14); c = await full(); check(near(c[key], 0.25), "a quarter of the way"); check(near((await fills())[i], 0.25, 0.026), "its fill shows it");
      await move(2, p.x, at(p, t) - 56); c = await full(); check(c[key] === 1 && !c.handbrake, "full, without touching drift");
      await move(2, p.x, at(p, t) - 28); c = await full(); check(near(c[key], 0.5), "sliding back eases off");
      await up(2); await full();
      await down(2, p.x, at(p, t)); c = await full(); check(c[key] === 0, "pressing again starts at zero, not where it was left"); await up(2); await full();
    }
    await press(2, p.x, at(p, 0.5), 0.5); await move(2, p.x, at(p, 0.1)); c = await full(); check(c[key] === 0, `sliding below the start is zero ${name}`);
    await move(2, p.x, at(p, 0.1) - 14); c = await full(); check(near(c[key], 0.25), "and it answers at once on the way up again"); await up(2); await full();
  }
  // the reported case: flat out, brake, back on the throttle, by lifting and by sliding across
  await press(2, gas.x, at(gas, 0.5), 1); await full(); await up(2); await press(2, brake.x, at(brake, 0.5), 1); c = await full(); check(c.brake === 1 && c.throttle === 0, "straight, then brake");
  await up(2); await down(2, gas.x, at(gas, 0.92)); c = await full(); check(c.throttle === 0, "after the turn the throttle starts at zero"); await up(2); await full();
  await press(2, gas.x, at(gas, 0.4), 1); await move(2, brake.x, at(gas, 0.4) - 56); c = await full(); check(c.brake === 0 && c.throttle === 0, "sliding across: brake starts at zero");
  await move(2, brake.x, at(gas, 0.4) - 112); c = await full(); check(c.brake === 1 && !c.handbrake, "and still has its full travel, without drifting");
  await move(2, gas.x, at(gas, 0.4)); c = await full(); check(c.brake === 0 && c.throttle === 0, "back across and down: throttle at zero"); await move(2, gas.x, at(gas, 0.4) - 28); c = await full(); check(near(c.throttle, 0.5), "then up for power"); await up(2); await full();

  // easing: 20 per second both ways, the same at any frame rate
  await press(2, gas.x, at(gas, 0.3), 1);
  c = await read(30, 0.02); check(near(c.throttle, 0.4, 1e-6), "throttle eases in at 20 per second");
  c = await read(30, 0.01); c = await read(30, 0.01); check(near(c.throttle, 0.8, 1e-6), "two short frames equal one long one");
  await full(); await up(2); c = await read(30, 0.02); check(near(c.throttle, 0.6, 1e-6), "and eases out at 20 per second"); c = await full(); check(c.throttle === 0, "lifting ends it");
  await press(2, brake.x, at(brake, 0.3), 1); c = await read(30, 0.02); check(near(c.brake, 0.4, 1e-6), "brake eases in the same way"); await full(); await up(2); c = await read(30, 0.02); check(near(c.brake, 0.6, 1e-6), "and out"); await full();

  // one thumb is enough
  await down(2, gas.x, at(gas, 0.25)); await move(2, gas.x, 40); c = await full(); check(c.throttle === 1 && !c.handbrake, "sliding up off the pedal keeps it held");
  await move(2, 840, 40); c = await full(); check(c.throttle === 1 && c.brake === 0, "sliding off the outer edge keeps it held"); await up(2); await full();
  const edge = (gas.x - gas.width / 2 + brake.x + brake.width / 2) / 2, low = at(gas, 0.25);
  await press(2, gas.x, low, 0.5); await move(2, edge - 14, low - 28); c = await full(); check(near(c.throttle, 0.5) && c.brake === 0, "a thumb that wanders a little over the gap keeps its throttle");
  await move(2, edge - 18, low - 28); await move(2, edge - 18, low - 56); c = await full(); check(c.throttle === 0 && near(c.brake, 0.5), "further across is the brake");
  await move(2, edge + 14, low - 56); c = await full(); check(near(c.brake, 0.5) && c.throttle === 0, "the same on the way back"); await up(2); await full();

  await press(2, gas.x, at(gas, 0.5), 1); await full(); await move(2, drift.x, drift.y); c = await full();
  check(c.throttle === 1 && c.handbrake === 1 && c.brake === 0, "throttle onto drift: power slide");
  check(await page.locator(".ctl:not(.ghost) .pad.gas.on").count() === 1 && await page.locator(".ctl:not(.ghost) .pad.drift.on").count() === 1, "both light up");
  await move(2, gas.x, drift.y + 30); c = await full(); check(c.handbrake === 0 && c.throttle > 0.7, "sliding back down stops the drift and keeps the throttle"); await up(2); await full();
  await down(2, gas.x, at(gas, 0.2)); await move(2, gas.x, drift.y); c = await full(); check(c.throttle === 1 && c.handbrake === 1, "a fast flick in one move does the same"); await up(2); await full();
  await press(2, brake.x, at(brake, 0.5), 1); await move(2, brake.x, drift.y); c = await full(); check(c.brake === 1 && c.handbrake === 1 && c.throttle === 0, "brake onto drift holds both");
  await snap("12-brake-drift-844x390"); await up(2); await full();
  await down(2, drift.x, drift.y); c = await full(); check(c.handbrake === 1 && c.brake === 0 && c.throttle === 0, "a thumb landing on drift only drifts");
  await move(2, gas.x, at(gas, 0.9)); c = await full(); check(c.handbrake === 0 && c.throttle === 0 && c.brake === 0, "and sliding down onto a pedal starts it at zero"); await up(2); await full();
  // real thumbs move gradually: up is always drift, straight across is always the other pedal, from any height
  const slide = async (x0, y0, x1, y1, n = 20) => { await down(2, x0, y0); for (let i = 1; i <= n; i++) await move(2, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); const q = { ...await full() }; await up(2); await full(); return q; };
  for (const t of [0.1, 0.4, 0.75, 0.95]) {
    const top = Math.min(drift.y, at(gas, t) - 70);
    let q = await slide(gas.x, at(gas, t), gas.x - 10, top); check(q.throttle === 1 && q.handbrake === 1 && q.brake === 0, `rolling up from ${t * 100}% throttle: power slide, no brake`);
    q = await slide(gas.x, at(gas, t), brake.x, at(brake, t)); check(q.brake === 0 && q.handbrake === 0 && q.throttle === 0, `straight across from ${t * 100}% throttle: brake at zero, no drift`);
    q = await slide(brake.x, at(brake, t), brake.x + 10, top); check(q.brake === 1 && q.handbrake === 1 && q.throttle === 0, `rolling up from ${t * 100}% brake: brake and drift`);
  }
  await press(2, gas.x, at(gas, 0.3), 1); await press(3, brake.x, at(brake, 0.3), 1); c = await full(); check(c.throttle === 1 && c.brake === 1 && c.steer === -1, "two fingers on two pedals work together");
  await up(3); c = await full(); check(c.throttle === 1 && c.brake === 0, "lifting one leaves the other");
  await down(3, drift.x, drift.y); c = await full(); check(c.throttle === 1 && c.handbrake === 1 && c.steer === -1, "three thumbs and fingers at once");
  await up(3); await up(2); await up(1);
  for (let i = 0; i < 3; i++) c = await read(); check(c.steer > -1 && c.steer < 0, "steering eases back on release");
  for (let i = 0; i < 12; i++) c = await read(); check(c.steer === 0 && c.handbrake === 0 && c.throttle === 0, "and is centred within a quarter second");
  const layout = await page.evaluate(() => T.input.layout);
  check(layout.side === "left" && layout.lock === 70 && layout.throttle.right === 844 && layout.throttle.bottom === 390 && layout.brake.right < layout.throttle.right && layout.drift.bottom < layout.brake.top, "layout reports where the pedals are");

  await down(1, 200, 250); await move(1, 260, 250); await press(2, brake.x, brake.y, 1); await full();
  await page.evaluate(() => dispatchEvent(new Event("blur"))); c = await read(); check(c.steer === 0 && c.brake === 0, "blur releases everything");
  await up(2); await up(1);
  await down(1, 200, 250); await move(1, 270, 250); await page.evaluate(() => dispatchEvent(new Event("orientationchange"))); c = await read(); check(c.steer === 0, "rotating the phone releases everything");
  await up(1);
  await down(1, 200, 250); await move(1, 270, 250); await cdp.send("Input.dispatchTouchEvent", { type: "touchCancel", touchPoints: [] }); fingers.clear(); for (let i = 0; i < 20; i++) c = await read(); check(c.steer === 0, "a cancelled touch is released");

  await log(); const cam = await mid('[data-k="camera"]'); await down(1, cam.x, cam.y); await up(1);
  const res = await mid('[data-k="reset"]'); await down(1, res.x, res.y); await up(1);
  let l = await log(); check(l.filter(x => x === "camera").length === 1 && l.includes("reset"), "camera and reset buttons fire once");
  const look = await mid('[data-k="look"]'); await down(1, look.x, look.y); c = await read(); check(c.look === 1, "look back while held"); await up(1); c = await read(); check(c.look === 0, "and forward again");
  await page.locator('[data-k="pause"]').tap(); check((await log()).includes("pause") && await page.locator(".pause .panel").isVisible(), "pause button opens the pause screen");
  await page.keyboard.press("Escape"); check((await log()).join() === "resume", "Escape resumes exactly once");
  await page.keyboard.press("p"); check((await log()).join() === "pause", "P pauses exactly once");
  await page.locator('.pause [data-act="settings"]').tap(); await page.keyboard.press("Escape");
  check((await log()).length === 0 && await page.locator(".pause .panel").isVisible(), "Escape in settings closes settings only");
  await page.locator('.pause [data-act="resume"]').tap(); await log();

  // keyboard ramps
  await page.keyboard.down("ArrowRight"); c = await read(5); check(c.steer > 0 && c.steer < 0.15, `keyboard steering ramps (${c.steer.toFixed(2)} after one frame)`);
  const slow = (await read(5, 0.1)).steer; await page.keyboard.up("ArrowRight"); await read(0, 1); await page.keyboard.down("ArrowRight"); const fast = (await read(80, 0.1)).steer;
  check(fast < slow, `and winds on more slowly at speed (${fast.toFixed(2)} < ${slow.toFixed(2)})`); await page.keyboard.up("ArrowRight"); await read(0, 1);
  await page.keyboard.down("Space"); for (let i = 0; i < 8; i++) c = await read(); check(c.handbrake === 1, "space is the handbrake"); await page.keyboard.up("Space");
  check(await page.evaluate(() => getComputedStyle(document.querySelector(".ctl:not(.ghost) .pads")).display === "none"), "pedals hide when driving by keyboard");

  // gamepad, standard and wheel
  const pad = async spec => { await page.evaluate(s => { const buttons = Array.from({ length: 17 }, (_, i) => ({ value: s.buttons?.[i] || 0 })); navigator.getGamepads = () => [{ index: 0, connected: true, id: s.id, mapping: s.mapping, axes: s.axes, buttons }]; }, spec); return read(); };
  c = await pad({ id: "Pad", mapping: "standard", axes: [0.08, 0, 0, 0], buttons: { 6: 0.6 } }); check(c.steer === 0 && Math.abs(c.brake - 0.6) < 0.01, "stick dead zone, analog trigger");
  c = await pad({ id: "Pad", mapping: "standard", axes: [0.6, 0, 0, 0] }); check(c.steer > 0.3 && c.steer < 0.6, "stick is curved");
  c = await pad({ id: "Logitech G29 Racing Wheel", mapping: "", axes: [-0.5, 0, 0, 0, 0, 0] }); check(c.steer === -0.5 && c.brake === 0, "wheel is linear; untouched pedals read zero");
  await pad({ id: "Logitech G29 Racing Wheel", mapping: "", axes: [0, 0, -1, 0, 0, -1] }); c = await pad({ id: "Logitech G29 Racing Wheel", mapping: "", axes: [0, 0, 1, 0, 0, 0] });
  check(c.brake === 0.5, "separate pedal axes map -1..1 to 0..1");
  await page.evaluate(() => { navigator.getGamepads = () => []; });

  // steering on the right mirrors the pedals
  const set = (auto, side) => page.evaluate(([a, sd]) => { T.input.setEnabled(true); T.settings.autoThrottle = a; T.settings.steerSide = sd; T.input.setSettings(T.settings); T.ui.show("pause"); T.ui.show("race", { race: T.race, resumed: true }); T.drive(); }, [auto, side]);
  await set(false, "right");
  await down(9, 40, 200); await up(9); c = await full(); check(c.throttle === 0, "no throttle once the thumb has lifted");
  const g2 = await mid(".pad.gas"), b2 = await mid(".pad.brake"), d2 = await mid(".pad.drift");
  check(g2.x < b2.x && b2.x < 422 && d2.x < 422, "pedals move to the left when steering is on the right, throttle outermost");
  await down(1, 600, 250); await move(1, 660, 250); await press(2, g2.x, at(g2, 0.4), 1); c = await full(); check(c.throttle === 1 && c.steer > 0.5 && c.brake === 0, "throttle and steering together");
  await move(2, b2.x, at(b2, 0.4)); await move(2, b2.x, at(b2, 0.4) - 56); c = await full(); check(c.throttle === 0 && c.brake === 1, "sliding from throttle to brake");
  await move(2, g2.x, at(g2, 0.4)); await move(2, g2.x, at(g2, 0.4) - 56); await move(2, d2.x, d2.y); c = await full(); check(c.throttle === 1 && c.handbrake === 1, "and throttle onto drift");
  await up(2); await up(1); await full();
  await page.screenshot({ path: `${OUT}/13-manual-right-844x390.png` });

  // Follow actual thumb inputs through the same assist used by the simulation.
  const assisted = () => page.evaluate(async () => {
    const { assist, createCar } = await import("/js/physics.js");
    const car = createCar(T.CARS[0], true);
    car.speed = 40;
    const raw = T.input.read(1, car.speed);
    for (let i = 0; i < 120; i++) assist(car, raw, 1 / 120, T.settings.steerHelp, T.settings.autoThrottle, false);
    return { ...raw, throttle: car.throttle };
  });
  await set(true, "left");
  c = await assisted(); check(c.throttle === 1 && c.brake === 0, "automatic throttle is full with no touches");
  check(!(await page.locator(".ctl:not(.ghost) .pad.gas").isVisible()), "no throttle pedal in automatic");
  const ab = await mid(".pad.brake"), ad = await mid(".pad.drift");
  await down(1, 200, 250); await move(1, 130, 250);
  c = await assisted(); check(near(c.throttle, .35) && c.steer === -1, "full steering at speed reduces automatic throttle");
  await press(2, ab.x, ab.y, 0.5); c = await assisted(); check(near(c.brake, 0.5) && c.throttle === 0 && c.steer === -1, "a half brake press cuts power while steering");
  await up(2); c = await assisted(); check(c.brake === 0 && near(c.throttle, .35) && c.steer === -1, "lifting the brake thumb keeps steering and restores cornering power");
  await press(2, ab.x, ab.y, 0.5); await full(); await move(2, ad.x, ab.y - 28); c = await full(); check(near(c.brake, 0.5) && c.handbrake === 1, "sliding from brake onto drift holds both");
  await up(2); await full(); await down(2, ad.x, ad.y); c = await assisted(); check(c.handbrake === 1 && c.brake === 0 && c.throttle === .75, "drift keeps the automatic drift throttle");
  await up(2); await up(1);
  await page.evaluate(() => { T.settings.autoThrottle = true; T.ui.show("menu"); T.ui.show("race", { race: T.race }); });

  // nothing is written to the page on frames where nothing changed
  const writes = await page.evaluate(async () => {
    T.drive(); T.input.read(0.016, 30); let n = 0; const seen = [];
    const o = new MutationObserver(m => { n += m.length; seen.push(...m.map(x => x.target.className || x.target.nodeName)); }); o.observe(document.getElementById("ui"), { subtree: true, attributes: true, childList: true, characterData: true });
    for (let i = 0; i < 60; i++) { T.ui.frame(T.race, 0.016); T.input.read(0.016, 30); }
    await new Promise(r => setTimeout(r, 50)); o.disconnect(); return { n, seen };
  });
  check(writes.n === 0, "60 unchanged frames write nothing to the page " + JSON.stringify(writes.seen.slice(0, 5)));
  // saved settings: the old automatic default is dropped once, later choices stay; the guide shows once more
  const reload = async (game, menu) => { await page.evaluate(([g, m]) => { localStorage.setItem("garage-gp", JSON.stringify(g)); localStorage.setItem("garage-gp-menu", JSON.stringify(m)); }, [game, menu]); await page.reload(); await page.waitForFunction(() => window.T); await page.evaluate(() => T.menu()); };
  await reload({ autoThrottle: true, sound: 0.2 }, { coached: true, coached2: true });
  check(await page.evaluate(() => T.settings.autoThrottle === false && T.settings.controls === 2 && T.settings.sound === 0.2), "a returning player gets the throttle, other settings kept");
  await page.locator('[data-act="go"]').tap(); check(await page.locator(".coach").isVisible(), "and sees the new guide once");
  await page.locator(".coach .go").tap(); await page.reload(); await page.waitForFunction(() => window.T); await page.evaluate(() => T.menu());
  await log(); await page.locator('[data-act="go"]').tap(); check(!(await page.locator(".coach").isVisible()) && (await log()).some(x => x.startsWith("start:")), "but only once");
  await page.evaluate(() => T.menu());
  await page.locator('.menu [data-act="settings"]').tap(); await page.locator('[data-switch="driftButton"]').tap(); check((await log()).includes("setting:driftButton=true"), "the drift button can be switched on in Settings"); await page.locator('.sheet [data-act="done"]').tap();
  await reload({ autoThrottle: true, controls: 2, driftButton: true }, {});
  check(await page.evaluate(() => T.settings.autoThrottle === true), "automatic throttle chosen since the change is respected");
  await page.locator('[data-act="go"]').tap(); const autoHelp = await page.locator(".coach").innerText();
  check(autoHelp.includes("by itself") && !autoHelp.includes("Throttle") && autoHelp.includes("Slide onto it from Brake."), "and the guide's wording fits automatic mode");
  await page.evaluate(() => localStorage.clear()); await ctx.close();

  await upright(browser, server, errors);
  check(!errors.length, "no page errors " + errors.join(" | "));
  console.log(`${passed} checks passed`);
  await browser.close(); server.close();
})().catch(e => { console.error(e.message); process.exit(1); });
