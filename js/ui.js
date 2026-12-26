// Screens and race display. Writes to the page only when something changes.
import { point, rect, turned } from "./stage.js";
import { PC } from "./pc/detect.js";
import { CLASSES } from "./cars.js";
import { medal } from "./medals.js";
import { createGaps } from "./gaps.js";
import { POINTS, ROUNDS, lapsAt, round, over, standings } from "./cup.js";
const MENU_KEY = "garage-gp-menu";
const MODES = [["race", "Race"], ["trial", PC ? "Time trial" : "Trial"]], LAPS = [[1, "1"], [3, "3"], [5, "5"]], LEVELS = [[0, "Easy"], [1, "Fair"], [2, "Hard"]];
const STATS = [["speed", "Speed"], ["accel", "Acceleration"], ["grip", "Grip"], ["brakes", "Brakes"], ["drift", "Drift"]];
const SETTINGS = [
  ["camera", "Camera", [["chase", "Chase"], ["far", "Far"], ["driver", "Driver"]]],
  ["autoThrottle", "Automatic throttle", null],
  ["steerHelp", "Steering help", null],
  ["driftButton", "Drift button", null],
  ["steerSide", "Steering side", [["left", "Left"], ["right", "Right"]]],
  ["sound", "Sound volume", "range"],
  ["units", "Speed in", [["km/h", "km/h"], ["mph", "mph"]]],
  ["quality", "Graphics", [...(PC ? [[2, "Ultra"]] : []), [1, "High"], [0, "Light"]]],
  ["line", "Racing line", null]
].filter(([k]) => !PC || k !== "driftButton" && k !== "steerSide");                      // those two are for thumbs
const SHORTCUTS = PC ? `<p class="shortcuts"><kbd>↑ ↓ ← →</kbd> or <kbd>W A S D</kbd> drive, <kbd>Space</kbd> handbrake, <kbd>C</kbd> camera, <kbd>B</kbd> look back, <kbd>R</kbd> back on track, <kbd>Esc</kbd> pause</p>` : "";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const ordinal = n => n + (["th", "st", "nd", "rd"][(n % 100 - n % 10 !== 10) * (n % 10 < 4) * (n % 10)]);
export const lapClock = (t, places = 2) => {
  if (!(t > 0) || !isFinite(t)) return "–:––";
  const p = 10 ** places, u = Math.floor(t * p), m = Math.floor(u / (60 * p)), s = (u - m * 60 * p) / p;
  return `${m}:${s < 10 ? "0" : ""}${s.toFixed(places)}`;
};
const ping = name => dispatchEvent(new CustomEvent("gp:ui", { detail: name }));       // audio.js listens
const seg = (name, label, options) => `<div class="seg" role="radiogroup" aria-label="${label}" data-seg="${name}">${options.map(([v, t]) => `<button type="button" role="radio" data-v="${v}">${t}</button>`).join("")}</div>`;
const GEAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.4"/><circle cx="9" cy="17" r="2.4"/></svg>';
const TROPHY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4h10v5a5 5 0 0 1-10 0zM7 6H3.5c0 3 1.5 4.5 4 4.5M17 6h3.5c0 3-1.5 4.5-4 4.5M12 14v4M8 20h8"/></svg>';
const ARROW = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;

// a car colour that still shows on the white card and on the dark race plates
function shades(hex) {
  const n = parseInt(String(hex || "#888888").slice(1), 16), c = [n >> 16 & 255, n >> 8 & 255, n & 255];
  const lum = (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255;
  const mix = (to, t) => `rgb(${c.map((v, i) => Math.round(v + (to[i] - v) * t))})`;
  return { paint: hex, onCard: lum > 0.66 ? mix([30, 35, 38], 0.35) : hex, onDark: lum < 0.35 ? mix([255, 255, 255], 0.45) : hex };
}

export function createUI(root, { cars, tracks, settings, on }) {
  const stored = (() => { try { return JSON.parse(localStorage.getItem(MENU_KEY) || "{}") || {}; } catch { return {}; } })();
  const opt = Object.assign({ mode: "race", laps: 3, difficulty: 0, rivals: "class" }, stored);
  const classes = PC ? CLASSES.filter(([k]) => cars.some(c => c.cls === k)) : [], className = k => CLASSES.find(q => q[0] === k)?.[1];      // a phone's five cars always race together
  // a circuit with a second version shows as one track, with a choice of its own under it
  const trackOf = id => tracks.find(t => t.id === id) || tracks[0], base = id => trackOf(id).variantOf || trackOf(id).id, versions = id => tracks.filter(t => base(t.id) === id);
  const remember = () => { try { localStorage.setItem(MENU_KEY, JSON.stringify(opt)); } catch { /* private mode */ } };
  let index = Math.max(0, cars.findIndex(c => c.id === settings.car)), screen = "", sheetFrom = null;
  const touchy = "ontouchstart" in window || navigator.maxTouchPoints > 0 || matchMedia("(pointer: coarse)").matches;

  const wrap = document.createElement("div");
  wrap.className = "gp";
  wrap.innerHTML = `
  <section class="screen loading" data-screen="loading" hidden>
    <div class="kerb"></div><h1>Garage Grand Prix</h1><p class="what">Opening the garage</p>
    <div class="bar" role="progressbar" aria-label="Loading" aria-valuemin="0" aria-valuemax="100"><i></i></div><p class="turn">Turn your phone sideways</p>
  </section>

  <section class="screen menu" data-screen="menu" hidden>
    <div class="stage">
      <header><button type="button" class="round" data-act="settings" aria-label="Settings">${GEAR}</button><h1>Garage Grand Prix<small></small></h1></header>
      <div class="offline" hidden><span role="status"></span><button type="button" hidden>Retry</button></div>
      <div class="record" hidden><p><span>Best lap</span><b></b></p><ol></ol></div>
      <button type="button" class="round arrow prev" data-act="prev" aria-label="Previous car">${ARROW("M15 4l-8 8 8 8")}</button>
      <button type="button" class="round arrow next" data-act="next" aria-label="Next car">${ARROW("M9 4l8 8-8 8")}</button>
      ${classes.length > 1 ? `<div class="seg classes" role="radiogroup" aria-label="Class">${classes.map(([k, t]) => `<button type="button" role="radio" data-class="${k}">${t}</button>`).join("")}</div>` : ""}
      <div class="dots">${cars.map((c, i) => `<button type="button" data-car="${i}" aria-label="${esc(c.name)}"><i></i></button>`).join("")}</div>
    </div>
    <div class="side">
      <article class="card" aria-live="polite">
        <div class="kerb"></div>
        <h2></h2><p class="maker"></p>
        <dl class="stats">${STATS.map(([k, t]) => `<div><dt>${t}</dt><dd><i data-stat="${k}"></i></dd></div>`).join("")}</dl>
        <p class="blurb"></p>
        <dl class="facts">${["Power", "Weight", "0–100", "Top speed"].map(t => `<div><dt>${t}</dt><dd></dd></div>`).join("")}</dl>
      </article>
      <div class="setup">
        <div class="row">${seg("set:track", "Track", tracks.filter(t => !t.variantOf).map(t => [t.id, t.name]))}${seg("mode", "Mode", MODES)}</div>
        ${tracks.filter(t => !t.variantOf && versions(t.id).length > 1).map(t => `<div class="row version" data-of="${t.id}" hidden>${seg("version", t.name + " version", versions(t.id).map(v => [v.id, v.variant]))}</div>`).join("")}
        <div class="row rules"><div class="lapbox">${seg("laps", "Laps", LAPS)}<span class="free">Unlimited laps</span></div>${seg("difficulty", "Difficulty", LEVELS)}</div>
        ${classes.length > 1 ? `<div class="row rivals">${seg("rivals", "Rivals", [["class", "Same class"], ["all", "All classes"]])}</div>` : ""}
        <div class="row"><button type="button" class="tocup" data-act="cup">${TROPHY}<span>Cup</span></button><button type="button" class="go" data-act="go">Go</button></div>
      </div>
    </div>
  </section>

  <section class="screen race" data-screen="race" hidden>
    <div class="hud tl"><div class="standing"><p class="pos"><span>Position</span><b></b></p><p class="lap"><span>Lap</span><b></b></p></div>
      <div class="times"><p><span>Time</span><b class="now"></b></p><p><span>Best</span><b class="best"></b></p><p class="goal" hidden><span></span><b></b></p><p class="delta"><span></span><b></b></p></div>
      ${PC ? "" : `<div class="gaps" hidden><p class="up"><i>▲</i><span></span><b></b></p><p class="down"><i>▼</i><span></span><b></b></p></div>`}</div>
    <div class="hud map"></div>
    <div class="hud dash"><div class="revs"><i></i></div><p><b class="speed">0</b><span class="unit"></span></p><p class="gear"><span>Gear</span><b>N</b></p>
      <div class="draft"><span>Slipstream</span><i></i></div></div>
    <div class="lights" hidden><div><i></i><i></i><i></i><i></i><i></i></div><b></b></div>
    <div class="toast" role="status"></div>
    <div class="wrongway" role="alert" hidden>Wrong way. Turn around.</div>
  </section>

  <section class="screen pause" data-screen="pause" hidden>
    <div class="panel" role="dialog" aria-label="Paused"><div class="kerb"></div><h2>Paused</h2>
      <button type="button" class="go" data-act="resume">Resume</button>
      <button type="button" data-act="restart">Restart</button>
      <button type="button" data-act="settings">Settings</button>
      <button type="button" data-act="quit">Quit to garage</button></div>
  </section>

  <section class="screen results" data-screen="results" hidden>
    <div class="panel" role="dialog" aria-label="Results"><div class="kerb"></div><h2></h2><p class="sub"></p>
      <table><thead><tr><th>Pos</th><th>Car</th><th>Time</th><th>Best lap</th></tr></thead><tbody></tbody></table>
      <div class="row"><button type="button" class="go" data-act="restart">Race again</button><button type="button" data-act="quit">Back to garage</button></div></div>
  </section>

  <section class="screen results cup" data-screen="cup" hidden>
    <div class="panel" role="dialog" aria-label="Cup"><div class="kerb"></div><h2></h2><p class="sub"></p>
      <table hidden><thead><tr><th>Pos</th><th>Car</th>${ROUNDS.map(id => `<th>${esc(trackOf(id).name)}</th>`).join("")}<th>Points</th></tr></thead><tbody></tbody></table>
      <div class="plan"><ol></ol><p class="points"></p><div class="row rules"><div class="lapbox">${seg("laps", "Laps", LAPS)}</div>${seg("difficulty", "Difficulty", LEVELS)}</div></div>
      <div class="row"><button type="button" class="go" data-act="cupgo"></button><button type="button" data-act="cupnew">Start over</button><button type="button" data-act="quit">Back to garage</button></div></div>
  </section>

  <section class="sheet" hidden>
    <div class="panel" role="dialog" aria-label="Settings"><div class="kerb"></div>
      <div class="head"><h2>Settings</h2><button type="button" class="go" data-act="done">Done</button></div>
      <div class="rows">${SETTINGS.map(([k, label, o]) => `<div class="set"><span>${label}</span>${
        o === "range" ? `<input type="range" min="0" max="1" step="0.05" data-range="${k}" aria-label="${label}">`
        : o ? seg("set:" + k, label, o)
        : `<button type="button" role="switch" class="switch" data-switch="${k}" aria-label="${label}"><i></i></button>`}</div>`).join("")}</div>
    ${SHORTCUTS}<p class="credit">Track maps: TUMFTM racetrack database, track-atlas, IGN, © OpenStreetMap contributors. 3D: three.js.</p></div>
  </section>

  <section class="coach" hidden>
    <div class="ctl ghost"><div class="pads"><div class="pad brake"><span>Brake</span></div><div class="pad drift"><span>Drift</span></div><div class="pad gas"><span>Throttle</span></div></div></div>
    <div class="tip steer"><div class="ring">${ARROW("M7 6l-6 6 6 6M17 6l6 6-6 6M2 12h20")}</div><p><b>Steer</b> Put a thumb down anywhere on this side and slide left or right.</p></div>
    <div class="tip brake"><p class="throttle"><b>Throttle</b> Press, then slide up for more power. Every press starts at zero.</p><p><b>Brake</b> <span class="how"></span></p><p class="drifting"><b>Drift</b> <span class="slide"></span></p><p class="auto">The car accelerates by itself.</p></div>
    <button type="button" class="go" data-act="start">Start</button>
  </section>`;
  root.appendChild(wrap);

  const $ = s => wrap.querySelector(s), $$ = s => [...wrap.querySelectorAll(s)];
  const screens = Object.fromEntries($$(".screen").map(e => [e.dataset.screen, e]));
  const sheet = $(".sheet"), coach = $(".coach");

  // layout follows the size of the container, not of the phone's screen
  const fit = () => {
    const w = wrap.clientWidth, h = wrap.clientHeight; if (!w || !h) return;
    wrap.classList.toggle("land", w > h); wrap.classList.toggle("port", w <= h);
    wrap.classList.toggle("short", h < 440); wrap.classList.toggle("big", w >= 1100 && h >= 720);
    root.classList.toggle("port", w <= h);                                    // the touch controls sit beside .gp, not in it
    wrap.classList.toggle("w700", w <= 700);
    for (const n of [340, 385, 600, 740]) wrap.classList.toggle("h" + n, h <= n);
    if (screen === "menu") fitTitle();
  };
  fit();

  /* ── menu ── */
  const card = $(".card"), bars = $$("[data-stat]"), facts = $$(".facts dd"), dots = $$(".dots button");
  const title = card.querySelector("h2");
  function fitTitle() {                                                    // long names shrink to stay on one line
    title.style.fontSize = "";
    const room = title.clientWidth, need = title.scrollWidth;
    if (room && need > room) title.style.fontSize = `${(parseFloat(getComputedStyle(title).fontSize) * (room - 8) / need).toFixed(1)}px`;
  }
  function showCar() {
    const c = cars[index], col = shades(c.colour), mph = settings.units === "mph";
    for (const [k, v] of Object.entries(col)) wrap.style.setProperty("--car-" + k.toLowerCase(), v);
    if (c.accent) wrap.style.setProperty("--car-oncard", shades(c.accent).onCard);
    title.textContent = c.name;
    fitTitle();
    card.querySelector(".maker").textContent = `${c.maker}, ${c.year}${classes.length > 1 ? `, ${className(c.cls)} class` : ""}`;
    card.querySelector(".blurb").textContent = c.blurb || "";
    bars.forEach(b => { b.style.transform = `scaleX(${Math.max(0.03, Math.min(1, c.bars?.[b.dataset.stat] ?? 0))})`; });
    const f = c.facts || {};
    showRecord();
    [`${f.power_hp?.toLocaleString("en-GB")} hp`, `${f.weight_kg?.toLocaleString("en-GB")} kg`, `${f.est?.includes("zeroTo100") ? "~" : ""}${f.zeroTo100} s`,
      mph ? `${Math.round(f.top_kmh / 1.609344)} mph` : `${f.top_kmh} km/h`].forEach((t, i) => { facts[i].textContent = t; });
    const mine = cars.map((q, i) => i).filter(i => classes.length < 2 || cars[i].cls === c.cls), at = mine.indexOf(index);      // the dots are this class's cars,
    const from = Math.max(0, Math.min(at - 3, mine.length - 7)), seen = mine.slice(from, from + 7);                             // at most seven of them, moving along with the choice
    dots.forEach((d, i) => { d.setAttribute("aria-current", i === index); d.style.display = seen.includes(i) ? "" : "none"; });
    $$("[data-class]").forEach(b => { const is = b.dataset.class === c.cls; b.setAttribute("aria-checked", is); b.tabIndex = is ? 0 : -1; });
  }
  // Best time trial lap of this car on this track, and the medals. Worked out just after the tap, so the choice itself shows at once.
  const recordBox = $(".record"); let recordTimer = 0;
  function showRecord() {
    clearTimeout(recordTimer); if (!on.record) return;
    recordTimer = setTimeout(() => {
      if (screen !== "menu") return;
      const { time, goals } = on.record(cars[index].id, settings.track), won = medal(time, goals), at = trackOf(settings.track), name = at.variantOf ? at.variant.toLowerCase() : at.name;
      recordBox.querySelector("p span").textContent = time > 0 ? `Best lap, ${name}` : `No lap yet, ${name}`; recordBox.querySelector("p b").textContent = lapClock(time);
      recordBox.querySelector("ol").innerHTML = goals.map((g, i) => `<li class="${g.id}${i < won ? " won" : ""}${i === Math.min(won, 2) ? " next" : ""}" aria-label="${g.name}, ${lapClock(g.time, 1)}${i < won ? ", won" : ""}"><i></i>${lapClock(g.time, 1)}</li>`).join("");
      recordBox.hidden = false;
    }, 40);
  }
  function pick(i) {
    const n = (i + cars.length) % cars.length; if (n === index) return;
    index = n; settings.car = cars[n].id; showCar(); on.select?.(cars[n].id);
  }
  new ResizeObserver(fit).observe(wrap);
  let swipe = null;
  $(".stage").addEventListener("pointerdown", e => { if (!e.target.closest("button")) swipe = { ...point(e.clientX, e.clientY), id: e.pointerId }; });
  addEventListener("pointerup", e => {
    if (!swipe || e.pointerId !== swipe.id) return;
    const at = point(e.clientX, e.clientY), dx = at.x - swipe.x, dy = at.y - swipe.y; swipe = null;
    if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy)) pick(index + (dx < 0 ? 1 : -1));
  });
  addEventListener("pointercancel", () => { swipe = null; });

  function checks() {
    for (const s of $$("[data-seg]")) {
      const name = s.dataset.seg, val = name === "set:track" ? base(settings.track) : name === "version" ? settings.track : name.startsWith("set:") ? settings[name.slice(4)] : opt[name];
      for (const b of s.children) { const is = b.dataset.v === String(val); b.setAttribute("aria-checked", is); b.tabIndex = is ? 0 : -1; }
    }
    for (const b of $$("[data-switch]")) b.setAttribute("aria-checked", !!settings[b.dataset.switch]);
    $(".stage h1 small").textContent = trackOf(base(settings.track)).name;
    let several = false; for (const v of $$(".version")) { v.hidden = v.dataset.of !== base(settings.track); several ||= !v.hidden; } $(".side").classList.toggle("versions", several);
    $("[data-range]").value = settings.sound;
    $(".setup").classList.toggle("trial", opt.mode === "trial");
    wrap.dataset.side = settings.steerSide === "right" ? "right" : "left";
    wrap.dataset.auto = settings.autoThrottle === false ? "0" : "1";
    wrap.dataset.drift = settings.driftButton ? "1" : "0";
    const auto = settings.autoThrottle !== false;
    coach.querySelector(".throttle").hidden = auto; coach.querySelector(".auto").hidden = !auto;
    coach.querySelector(".drifting").hidden = !settings.driftButton;
    coach.querySelector(".how").textContent = auto ? "Press, then slide up to brake harder." : "Works the same. Slide across to swap pedals.";
    coach.querySelector(".slide").textContent = auto ? "Slide onto it from Brake." : "Keep sliding up from either pedal.";
  }
  function change(key, value) { settings[key] = value; checks(); on.setting?.(key, value); if (key === "track") showRecord(); }

  let run = null;                                                                   // what Go starts: a race, or the cup
  function start(what = race1) {
    run = what;
    if (touchy && !PC && !stored.coached3) { coach.hidden = false; coach.querySelector(".go").focus({ preventScroll: true }); return; }
    launch();
  }
  function launch() {
    coach.hidden = true; if (!stored.coached3) { stored.coached3 = opt.coached3 = true; remember(); }           // 3: shown again when the pedals changed
    run?.();
  }
  function race1() {
    on.start?.({ carId: cars[index].id, trackId: settings.track, mode: opt.mode, laps: opt.mode === "trial" ? 999 : opt.laps, difficulty: opt.difficulty, rivals: classes.length > 1 ? opt.rivals : "all" });
  }
  coach.addEventListener("click", launch);

  /* ── cup: the plan, then the points table after every race, then who won ── */
  const cupBox = screens.cup, lapWord = n => `${n} lap${n > 1 ? "s" : ""}`; let sure = 0, planning = false;
  function showCup() {
    const cup = planning ? null : on.cup?.() || null, q = s => cupBox.querySelector(s), done = cup && over(cup), n = cup ? round(cup) : 0, car = id => cars.find(c => c.id === id);
    q("table").hidden = !cup; q(".plan").hidden = !!cup; q('[data-act="cupnew"]').hidden = !cup || done; q('[data-act="cupnew"]').textContent = "Start over"; sure = 0;
    if (!cup) {
      const rivals = classes.length > 1 ? opt.rivals === "class" ? " Your rivals come from the same class." : " Your rivals come from all classes." : "";
      q("h2").textContent = "Cup"; q(".sub").textContent = `Three races in the ${cars[index].name}, with one points table.${rivals}`;
      q(".plan ol").innerHTML = ROUNDS.map((id, i) => `<li><b>${i + 1}</b><span>${esc(trackOf(id).name)}</span><em>${lapWord(lapsAt(opt, i))}</em></li>`).join("");
      q(".points").textContent = `Points for each place: ${POINTS.slice(0, classes.length > 1 && opt.rivals === "class" ? cars.filter(c => c.cls === cars[index].cls).length : cars.length).join(", ")}.`;
      q(".go").textContent = "Start the cup"; return;
    }
    const list = standings(cup), me = list.find(r => r.id === cup.car), level = LEVELS[cup.difficulty][1];
    q("h2").textContent = !done ? `Cup, race ${n + 1} of ${ROUNDS.length}` : me.position === 1 ? "You won the cup" : `You finished ${ordinal(me.position)} in the cup`;
    q(".sub").textContent = done ? `${car(cup.car).name}, ${level.toLowerCase()} rivals, ${me.total} points.` : `Next: ${trackOf(ROUNDS[n]).name}, ${lapWord(lapsAt(cup, n))}, in the ${car(cup.car).name}. ${level} rivals.`;
    q("tbody").innerHTML = list.map(r => `<tr class="${r.id === cup.car ? "me" : ""}"><td>${r.position}</td><td class="car"><i style="background:${car(r.id).colour}"></i>${esc(car(r.id).name)}${r.id === cup.car ? "<em>you</em>" : ""}</td>${ROUNDS.map((_, i) => `<td class="${r.each[i] === POINTS[0] ? "fast" : ""}">${r.each[i] ?? "–"}</td>`).join("")}<td class="total">${r.total}</td></tr>`).join("");
    q(".go").textContent = done ? "New cup" : `Race ${n + 1}: ${trackOf(ROUNDS[n]).name}`;
  }
  function cupGo() {
    const cup = planning ? null : on.cup?.();
    if (cup && over(cup)) { planning = true; showCup(); return; }
    start(cup ? () => on.nextRound?.() : () => on.newCup?.({ carId: cars[index].id, laps: opt.laps, difficulty: opt.difficulty, rivals: classes.length > 1 ? opt.rivals : "all" }));
  }
  function cupNew() {                                                               // throws a cup away, so it takes two taps
    const b = cupBox.querySelector('[data-act="cupnew"]');
    if (!sure) { sure = 1; b.textContent = "Tap again to erase"; } else { planning = true; showCup(); }
  }

  /* ── settings sheet ── */
  function openSheet() { sheetFrom = document.activeElement; sheet.hidden = false; document.body.dataset.screen = "settings"; checks(); sheet.querySelector('[data-act="done"]').focus({ preventScroll: true }); }
  function closeSheet() { sheet.hidden = true; document.body.dataset.screen = screen; if (screen === "menu") showCar(); sheetFrom?.focus({ preventScroll: true }); }
  const range = $("[data-range]");
  range.addEventListener("input", () => change("sound", +range.value));
  range.addEventListener("pointermove", e => {                             // turned, the browser doesn't follow a drag along the slider
    if (!turned || !e.buttons) return;
    const r = rect(range), v = range.value;
    range.value = (point(e.clientX, e.clientY).x - r.left - 8) / (r.width - 16);                    // 8 = half the knob
    if (range.value !== v) change("sound", +range.value);
  });

  const ACT = {
    prev: () => pick(index - 1), next: () => pick(index + 1), go: () => start(), start: () => {}, cup: () => show("cup"), cupgo: cupGo, cupnew: cupNew, settings: openSheet, done: closeSheet,
    resume: () => on.resume?.(), restart: () => on.restart?.(), quit: () => on.quit?.()
  };
  wrap.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.car != null) pick(+b.dataset.car);
    else if (b.dataset.class) { if (b.dataset.class !== cars[index].cls) pick(cars.findIndex(c => c.cls === b.dataset.class)); }
    else if (b.dataset.switch) change(b.dataset.switch, !settings[b.dataset.switch]);
    else if (b.parentNode.dataset.seg) {
      const name = b.parentNode.dataset.seg;
      if (name === "version") { if (settings.track !== b.dataset.v) { opt.version = { ...opt.version, [base(b.dataset.v)]: b.dataset.v }; remember(); change("track", b.dataset.v); } }
      else if (name === "set:track") { const v = b.dataset.v, last = opt.version?.[v]; if (base(settings.track) !== v) change("track", versions(v).some(t => t.id === last) ? last : v); }
      else if (name.startsWith("set:")) { const k = name.slice(4), v = k === "quality" ? +b.dataset.v : b.dataset.v; if (settings[k] !== v) change(k, v); }
      else { opt[name] = name === "mode" || name === "rivals" ? b.dataset.v : +b.dataset.v; remember(); checks(); if (screen === "cup") showCup(); }
    } else ACT[b.dataset.act]?.();
    if (!b.dataset.car && !["prev", "next"].includes(b.dataset.act)) ping("tick");
  });
  addEventListener("keydown", e => {
    if (e.defaultPrevented) return;
    const t = e.target, radio = t.getAttribute?.("role") === "radio", step = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
    if (radio && step && wrap.contains(t)) {                                 // arrows move within a choice
      const list = [...t.parentNode.children], n = list[(list.indexOf(t) + step + list.length) % list.length];
      e.preventDefault(); n.focus(); n.click(); return;
    }
    if (!sheet.hidden) { if (e.key === "Escape") { e.preventDefault(); closeSheet(); } return; }
    if (!coach.hidden) { if (e.key === "Escape") { coach.hidden = true; e.preventDefault(); } return; }
    if (screen === "cup" && e.key === "Escape") { e.preventDefault(); on.quit?.(); return; }
    if (screen === "menu" && (e.key === "ArrowLeft" || e.key === "ArrowRight") && t.type !== "range") { e.preventDefault(); pick(index + step); }
  });

  // turned, up and down in a short panel is side to side on the phone
  let drag = null;
  wrap.addEventListener("pointerdown", e => {
    const box = turned && !e.target.closest("input") && e.target.closest(".panel, .side");
    drag = box ? { box, id: e.pointerId, y: point(e.clientX, e.clientY).y, top: box.scrollTop } : null;
  });
  wrap.addEventListener("pointermove", e => { if (drag?.id === e.pointerId && e.buttons) drag.box.scrollTop = drag.top + drag.y - point(e.clientX, e.clientY).y; });

  /* ── loading ── */
  function progress(p, label) {
    const bar = $(".loading .bar");
    bar.firstChild.style.transform = `scaleX(${p})`; bar.setAttribute("aria-valuenow", Math.round(p * 100));
    if (label) $(".loading .what").textContent = label;
  }

  /* ── race display ── */
  const el = {
    pos: $(".pos b"), posBox: $(".pos"), lap: $(".lap b"), now: $(".now"), best: $(".times .best"), goal: $(".goal"), gaps: $(".gaps"), delta: $(".delta"), deltaLabel: $(".delta span"), deltaVal: $(".delta b"),
    speed: $(".speed"), unit: $(".unit"), gear: $(".gear b"), revs: $(".revs i"), draft: $(".draft"), draftBar: $(".draft i"),
    lights: $(".lights"), lamps: $$(".lights i"), count: $(".lights b"), toast: $(".toast"), wrong: $(".wrongway"), map: $(".map")
  };
  const cache = new Map();
  const changed = (key, v) => { if (cache.get(key) === v) return false; cache.set(key, v); return true; };
  const text = (node, v) => { if (changed(node, v)) node.textContent = v; };

  let gaps = null, gapsAt = 0, goals = [], dots2 = [], mapScale = null, info = { mode: "race", laps: 3 }, toastTimer = 0;
  const BIN = 40, trace = { cur: [], best: [], lap: 0, bin: -1, time: Infinity };

  function buildMap(race) {
    const track = race.track;
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (let i = 0; i < track.n; i++) { x0 = Math.min(x0, track.x[i]); x1 = Math.max(x1, track.x[i]); z0 = Math.min(z0, track.z[i]); z1 = Math.max(z1, track.z[i]); }
    const k = 100 / Math.max(x1 - x0, z1 - z0), W = (x1 - x0) * k + 14, H = (z1 - z0) * k + 14;
    mapScale = { x0, z0, k };
    const X = x => ((x - x0) * k + 7).toFixed(1), Z = z => ((z - z0) * k + 7).toFixed(1);
    let d = ""; for (let i = 0; i < track.n; i += 5) d += (i ? "L" : "M") + X(track.x[i]) + " " + Z(track.z[i]);
    const sn = Math.sin(track.h[0]) * 5, cs = Math.cos(track.h[0]) * 5;
    const list = [...race.cars].sort((a, b) => a.isPlayer - b.isPlayer);      // player drawn on top
    el.map.innerHTML = `<svg viewBox="0 0 ${W.toFixed(0)} ${H.toFixed(0)}" role="img" aria-label="Map of ${esc(track.name)}"><path class="under" d="${d}Z"/><path class="over" d="${d}Z"/>
      <line x1="${X(track.x[0] - sn)}" y1="${Z(track.z[0] - cs)}" x2="${X(track.x[0] + sn)}" y2="${Z(track.z[0] + cs)}"/>${list.map(c => `<circle r="${c.isPlayer ? 4.6 : 3.2}" class="${c.isPlayer ? "me" : ""}"${c.isPlayer ? "" : ` style="fill:${shades((c.spec || cars.find(q => q.id === c.id))?.colour).paint}"`}/>`).join("")}</svg>`;
    dots2 = [...el.map.querySelectorAll("circle")].map((node, i) => ({ node, car: list[i] }));
  }

  function newRace(data) {
    const race = data.race;
    info = { mode: data.mode || race?.mode || opt.mode, laps: data.laps || race?.laps || opt.laps };
    cache.clear(); trace.cur = []; trace.lap = 0; trace.bin = -1;
    trace.time = info.mode === "trial" && race?.player.bestLap > 0 ? race.player.bestLap : Infinity;
    const splits = data.splits;
    trace.best = splits?.time === trace.time && splits.bin === BIN && Array.isArray(splits.values) ? splits.values : [];
    goals = data.goals || []; gaps = el.gaps && race?.cars.length > 1 && race.track.length ? createGaps(race) : null; gapsAt = 0; if (el.gaps) el.gaps.hidden = true;
    el.delta.hidden = true; el.toast.textContent = ""; el.toast.className = "toast"; el.wrong.hidden = true; el.lights.hidden = true;
    screens.race.classList.toggle("trial", info.mode === "trial");
    if (race) {
      buildMap(race);
      const c = race.player?.spec || cars[index], col = shades(c.colour);
      wrap.style.setProperty("--car-ondark", col.onDark); wrap.style.setProperty("--car-paint", col.paint);
      frame(race, 0);
    }
  }

  function bestSplits() {
    return { time: trace.time, bin: BIN, values: trace.best };
  }

  function delta(p) {
    if (p.lap !== trace.lap) {
      if (trace.lap > 0 && p.lastLap > 0) {
        if (isFinite(trace.time)) showDelta("Last lap", p.lastLap - trace.time);
        if (p.lastLap < trace.time) { trace.time = p.lastLap; trace.best = trace.cur; }
      }
      trace.lap = p.lap; trace.cur = []; trace.bin = -1;
    }
    const bin = Math.floor((p.track?.s || 0) / BIN);
    if (bin === trace.bin || bin * BIN > p.lapTime * 120 + 80) return;        // still behind the line at the start
    trace.bin = bin; trace.cur[bin] = p.lapTime;
    if (p.lapTime > 3) {
      if (Number.isFinite(trace.best[bin])) showDelta("To best", p.lapTime - trace.best[bin]);
      else if (!el.delta.hidden) el.delta.hidden = true;
    }
  }
  function showDelta(label, d) {
    el.delta.hidden = false; text(el.deltaLabel, label);
    text(el.deltaVal, (d > 0.004 ? "+" : d < -0.004 ? "−" : "±") + Math.abs(d).toFixed(2));
    const slow = d > 0.004; if (changed("slow", slow)) el.delta.classList.toggle("slow", slow);
  }

  function frame(race) {
    const p = race.player; if (!p) return;
    const mph = settings.units === "mph";
    text(el.speed, String(Math.round(Math.abs(p.speed) * (mph ? 2.236936 : 3.6))));
    text(el.unit, mph ? "mph" : "km/h");
    text(el.gear, p.gear < 0 || p.speed < -0.5 ? "R" : p.gear ? String(p.gear) : "N");
    const rev = Math.round(Math.max(0, Math.min(1, p.rpm)) * 32) / 32;
    if (changed("rev", rev)) { el.revs.style.transform = `scaleX(${rev})`; el.revs.classList.toggle("high", rev > 0.9); }
    const draft = Math.round(Math.max(0, Math.min(1, p.draft || 0)) * 10) / 10;
    if (changed("draft", draft)) { el.draft.classList.toggle("on", draft > 0.05); el.draftBar.style.transform = `scaleX(${draft})`; }
    const total = race.cars.length;
    if (changed("solo", total < 2)) el.posBox.hidden = total < 2;
    text(el.pos, `${p.position}/${total}`);
    text(el.lap, info.mode === "trial" ? String(Math.max(1, p.lap)) : `${Math.max(1, Math.min(p.lap, info.laps))}/${info.laps}`);
    const running = race.phase === "racing" || race.phase === "finished";
    text(el.now, lapClock(running ? (p.finished ? p.lastLap : p.lapTime) : 0, 1));
    text(el.best, lapClock(p.bestLap));
    if (changed("goalFor", p.bestLap)) {                                       // time trial: the next medal to go for
      const g = goals[medal(p.bestLap, goals)]; el.goal.hidden = !g; if (g) { text(el.goal.children[0], g.name); text(el.goal.children[1], lapClock(g.time, 1)); el.goal.className = "goal " + g.id; }
    }
    if (running && !p.finished) delta(p);
    if (gaps) { gaps.update(); if (Math.abs(race.time - gapsAt) >= 0.25) { gapsAt = race.time; showGaps(race, p); } }
    const count = race.phase === "countdown" ? Math.ceil(race.countdown) : 0;
    if (changed("count", count)) { el.lights.hidden = !count; el.count.textContent = count || ""; }
    const lamps = count ? Math.min(5, Math.floor((3 - race.countdown) / 0.6) + 1) : 0;          // same timing as the start gantry
    if (changed("lamps", lamps)) el.lamps.forEach((l, i) => l.classList.toggle("on", i < lamps));
    if (changed("wrong", !!p.wrongWay)) el.wrong.hidden = !p.wrongWay;
    if (mapScale) for (const d of dots2) {
      const x = Math.round(((d.car.x - mapScale.x0) * mapScale.k + 7) * 2) / 2, y = Math.round(((d.car.z - mapScale.z0) * mapScale.k + 7) * 2) / 2;
      if (x !== d.x || y !== d.y) { d.x = x; d.y = y; d.node.setAttribute("transform", `translate(${x} ${y})`); }
    }
  }

  // seconds to the cars in front and behind, four times a second
  function showGaps(race, p) {
    const at = race.order.indexOf(p), on = race.phase === "racing" && !p.finished && race.time > 3;
    if (changed("gaps", on)) el.gaps.hidden = !on;
    if (!on) return;
    [race.order[at - 1], race.order[at + 1]].forEach((c, i) => {
      const row = el.gaps.children[i], show = !!c && !c.finished; if (changed(row, show)) row.hidden = !show;
      if (!show) return;
      const t = i ? gaps.between(p, c) : gaps.between(c, p);
      text(row.children[1], c.spec.short); text(row.children[2], t > 99 ? "1 min +" : t.toFixed(1));
    });
  }

  function flash(msg, kind = "info") {
    if (kind === "wrongway") { el.wrong.hidden = !msg; cache.set("wrong", !!msg); return; }
    if (!msg) return;
    el.toast.textContent = msg; el.toast.className = "toast " + kind;
    void el.toast.offsetWidth; el.toast.classList.add("on");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => el.toast.classList.remove("on"), kind === "go" ? 900 : 2200);
  }

  /* ── results ── */
  function showResults(data = {}) {
    const list = Array.isArray(data) ? data : data.results || [];
    const mine = data.race?.player?.id || cars[index].id, me = list.find(r => r.id === mine);
    const trial = (data.mode || info.mode) === "trial", best = Math.min(...list.map(r => r.bestLap > 0 ? r.bestLap : Infinity));
    const res = screens.results;
    res.querySelector("h2").textContent = trial ? "Session over" : !me ? "Results" : me.position === 1 ? "You won" : `You finished ${ordinal(me.position)}`;
    res.querySelector(".sub").textContent = me && me.bestLap > 0 ? `Your best lap: ${lapClock(me.bestLap)}${me.bestLap === best && list.length > 1 ? ", the fastest of the race" : ""}` : "";
    const go = res.querySelector(".go"); go.dataset.act = data.cup ? "cup" : "restart"; go.textContent = data.cup ? "Points table" : "Race again";
    res.querySelector("th:last-child").textContent = data.cup ? "Points" : "Best lap";
    res.querySelector("tbody").innerHTML = list.map(r => {
      const c = cars.find(q => q.id === r.id), time = r.position === 1 ? lapClock(r.time) : r.gap > 0 ? `${r.finished === false ? "~" : ""}+${r.gap.toFixed(2)}` : lapClock(r.time);   // ~ : still driving, estimated
      return `<tr class="${r.id === mine ? "me" : ""}"><td>${r.position}</td><td class="car"><i style="background:${c?.colour || "#888"}"></i>${esc(c?.name || r.name)}${r.id === mine ? "<em>you</em>" : ""}</td><td>${time}</td>${data.cup ? `<td>+${POINTS[r.position - 1] || 0}</td>` : `<td class="${r.bestLap === best ? "fast" : ""}">${lapClock(r.bestLap)}</td>`}</tr>`;
    }).join("");
  }

  function show(name, data = {}) {
    const prev = screen; screen = name;
    document.body.dataset.screen = name; wrap.dataset.screen = name;
    sheet.hidden = true; coach.hidden = true;
    for (const [n, node] of Object.entries(screens)) node.hidden = n !== name;
    let focus = null;
    if (name === "loading" && data.error) { const w = $(".loading .what"); w.textContent = data.error; w.setAttribute("role", "alert"); $(".loading .bar").hidden = true; }
    if (name === "menu") { const i = cars.findIndex(c => c.id === settings.car); if (i >= 0) index = i; showCar(); checks(); const c = on.cup?.(), going = c && !over(c); $(".tocup span").textContent = going ? `Cup ${round(c) + 1}/${ROUNDS.length}` : "Cup"; if (prev && prev !== "loading") focus = '[data-act="go"]'; }
    if (name === "race" && !(data.resumed && prev === "pause")) newRace(data);
    if (name === "race") { checks(); document.activeElement?.blur?.(); }
    if (name === "pause") focus = '[data-act="resume"]';
    if (name === "results") { showResults(data); focus = ".go"; }
    if (name === "cup") { planning = false; checks(); showCup(); focus = ".go"; }
    if (focus) screens[name].querySelector(focus).focus({ preventScroll: true });
  }

  document.addEventListener("visibilitychange", () => { if (document.hidden && screen === "race") on.pause?.(); });
  checks();
  return { show, frame, flash, progress, bestSplits, get selected() { return cars[index].id; } };
}
