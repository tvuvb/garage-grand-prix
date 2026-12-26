// Garage Grand Prix: joins the pieces. Renderer, loop, and switching between the garage and the race.
import "./stage.js";                                                              // first: everything is measured inside it
import { TRACKS, trackData, getTrack } from "./tracks.js";
import { CARS, CLASSES } from "./cars.js";
import { createRace, pickRivals, FIELD } from "./race.js";
import { createCup, restore, round, over, score, lapsAt, ROUNDS } from "./cup.js";
import { createCameraRig } from "./camera.js";
import { createInput, upgrade } from "./input.js";
import { createUI } from "./ui.js";
import { createAudio, ENGINES } from "./audio.js";
import { createScenery } from "./scenery.js";
import { createEffects } from "./effects.js";
import { loadModels, hasModels, addCar, createCarModel, createShowroom } from "./carmodel.js";
import { createLine } from "./line.js";
import { goals, medal, MEDALS } from "./medals.js";
import { createRecorder, createReplay, haunt } from "./ghost.js";
import { PC } from "./pc/detect.js";

const THREE = window.THREE, STEP = 1 / 120, KEY = "garage-gp";
const DEFAULTS = { camera: "chase", autoThrottle: false, controls: 2, steerHelp: true, driftButton: false, line: !PC, sound: 0.7, units: "km/h", steerSide: "left", quality: 1, car: "one1", track: "monza" };
const load = () => { try { return Object.assign({}, DEFAULTS, upgrade(JSON.parse(localStorage.getItem(KEY) || "{}"))); } catch { return { ...DEFAULTS }; } };
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(settings)); } catch { /* private mode: settings last for this visit */ } };
const settings = load();
// best time-trial lap per track and car, kept between visits
let bests = {}; try { bests = JSON.parse(localStorage.getItem(KEY + "-best") || "{}"); } catch { /* none saved */ }
if (!bests || typeof bests !== "object" || Array.isArray(bests)) bests = {};
for (const c of CARS) if (bests[c.id]) { bests["monza/" + c.id] ??= bests[c.id]; delete bests[c.id]; }      // saved when Monza was the only track
const bestKey = o => o.trackId + "/" + o.carId;
const saveBests = () => { try { localStorage.setItem(KEY + "-best", JSON.stringify(bests)); } catch { /* not kept */ } };
// the lap behind each record, for the ghost: one entry each, so saving one never rewrites the rest. Only used while it matches the record.
const ghostKey = o => KEY + "-ghost/" + bestKey(o);
const saveGhost = (o, lap) => { try { localStorage.setItem(ghostKey(o), JSON.stringify(lap)); } catch { /* no room: the record still counts, without a ghost */ } };
const loadGhost = o => { try { const g = JSON.parse(localStorage.getItem(ghostKey(o)) || "null"); return g && g.time === bests[bestKey(o)] ? createReplay(g) : null; } catch { return null; } };
// the cup in progress, or the last one finished
let cup = null, scored = true;                                                    // scored: this race's places are in the table
const saveCup = () => { try { localStorage.setItem(KEY + "-cup", JSON.stringify(cup)); } catch { /* lasts for this visit */ } };
const loadCup = () => { try { cup = restore(localStorage.getItem(KEY + "-cup"), CARS); } catch { cup = null; } };
function newCup(o) { cup = createCup({ car: o.carId, difficulty: o.difficulty, laps: o.laps, rivals: pickRivals(o.carId, (Math.random() * 1e9) | 0, o.rivals === "class").map(c => c.id) }); saveCup(); return nextRound(); }
function nextRound() { if (!cup || over(cup)) return; const n = round(cup); return startRace({ carId: cup.car, trackId: ROUNDS[n], mode: "race", laps: lapsAt(cup, n), difficulty: cup.difficulty, rivals: cup.field.slice(1), cup: true }); }
function scoreRace() { const list = race.results(); if (opts.cup && !scored) { scored = true; cup = score(cup, list); saveCup(); } return list; }
const calm = window.matchMedia?.("(prefers-reduced-motion: reduce)");
const knownCar = () => { if (!CARS.some(c => c.id === settings.car)) settings.car = CARS[0].id; };
if (!PC) knownCar();                                                             // a computer first adds its own cars, in boot()
settings.track = trackData(settings.track).id;
if (PC && !settings.pc) { settings.pc = 1; if (settings.quality) settings.quality = 2; }      // first visit on a computer

const canvas = document.getElementById("view"), root = document.getElementById("ui");
let track = getTrack(settings.track); const audio = createAudio();
let renderer, showroom, scene, camera, rig, scenery, effects, input, ui;
let mode = "loading", race = null, models = [], opts = null, clock = 0, last = 0, lights = -1, resultsAt = 0, hinted = false;
let line = null, recorder = null, replay = null, ghost = null;                              // racing line on the road; time trial: this lap, the best lap, its car
let W = 0, H = 0, ratio = 0, picture = null, hud = null;                                       // picture: the PC version's full-screen effects, null on a phone

// On a computer Graphics has a third step, Ultra (2), and starts there.
const ultra = () => PC && settings.quality === 2;
const draw = dt => picture && ultra() && race
  ? picture.render(scene, camera, { scenery, models, cars: race.cars, player: race.cars.indexOf(race.player), driver: rig.mode === "driver" && !view.look, dt, still: calm?.matches })
  : renderer.render(scene, camera);

const wait = () => new Promise(r => setTimeout(r, 0));                             // lets the loading bar paint
const painted = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));

/* ── size and sharpness ── */
const maxRatio = () => Math.min(window.devicePixelRatio || 1, settings.quality ? 2 : 1.25);
function resize(force) {
  const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight;
  if (!force && w === W && h === H) return;
  W = w; H = h; renderer.setPixelRatio(ratio || (ratio = maxRatio())); renderer.setSize(w, h, false);
  frameView();
}
// Sideways, slide the picture up a little so the speed panel doesn't cover the player's car.
function frameView() {
  if (!camera) return;
  camera.aspect = W / H;
  if (W > H && rig && rig.mode !== "driver") camera.setViewOffset(W, H, 0, Math.round(H * 0.085), W, H); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
}
// If a phone can't keep up, draw fewer pixels rather than drop frames; recover slowly.
const perf = { t: 0, n: 0, good: 0 };
function watchSpeed(raw) {
  perf.t += raw; if (++perf.n < 45) return;
  const ms = perf.t / perf.n * 1000; perf.t = perf.n = 0;
  // Low Power Mode holds the page at 30 fps whatever we draw: if fewer pixels didn't help, put the sharpness back and stop trying.
  if (perf.was) { const helped = ms < perf.was * 0.93; if (!helped) { ratio = perf.from; perf.capped = ms; resize(true); } perf.was = 0; if (!helped) return; }
  if (perf.capped && ms > perf.capped * 1.15) perf.capped = 0;
  if (ms > 21 && picture && ultra() && picture.level > 1) { picture.level--; return; }              // a computer that can't keep up: fewer effects first
  if (ms > 21 && ratio > 1 && !perf.capped) { perf.was = ms; perf.from = ratio; ratio = Math.max(1, ratio - 0.25); perf.good = 0; resize(true); }
  else if (ms < 17.2 && ratio < maxRatio() && ++perf.good > 14) { ratio = Math.min(maxRatio(), ratio + 0.25); perf.good = 0; resize(true); }
}

const view = { look: 0, aspect: 1 };

/* ── race ── */
function clearRace() { for (const m of models) { scene.remove(m.group); m.dispose(); } models = []; race = null; recorder = replay = null; dropGhost(); dropLine(); effects.clear(); }
function dropLine() { if (line) { scene.remove(line.mesh); line.dispose(); line = null; } }
function dropGhost() { if (ghost) { scene.remove(ghost.group); ghost.dispose(); ghost = null; } }
function showLine() { dropLine(); if (race && settings.line) { line = createLine(track, race.player.spec); line.update(race.player, 0); scene.add(line.mesh); } }
function showGhost() { replay = loadGhost(opts); if (replay && !ghost) { ghost = haunt(createCarModel(opts.carId, { lod: "lo" })); scene.add(ghost.group); } }
async function startRace(o) {
  o = { ...o, trackId: trackData(o.trackId || settings.track).id };
  if (o.trackId !== track.id) {                                                    // another circuit: build it behind the loading screen
    clearRace(); mode = "loading"; ui.show("loading"); ui.progress(0.3, "Building " + trackData(o.trackId).name); await painted();
    track = getTrack(o.trackId); buildWorld(); ui.progress(0.9); await painted();
  }
  const next = createRace({ track, playerId: o.carId, laps: o.laps, mode: o.mode, difficulty: o.difficulty, rivals: o.rivals, assists: { autoThrottle: settings.autoThrottle, steerHelp: settings.steerHelp } }), ids = next.cars.map(c => c.id);
  if (!hasModels(ids)) { mode = "loading"; ui.show("loading"); ui.progress(0.5, "Bringing out the cars"); await loadModels(ids); ui.progress(0.9); await painted(); }
  while (renderer.getContext().isContextLost()) { mode = "loading"; ui.show("loading"); await painted(); }      // the phone took the graphics away: wait for them
  const old = models; models = []; clearRace(); opts = o;                        // the old cars go last, so their shaders are reused
  if (!o.cup) { settings.car = o.carId; settings.track = o.trackId; save(); }         // a cup has its own car and tracks: the garage keeps your choice
  scored = false;
  race = next;
  models = race.cars.map(c => { const m = createCarModel(c.id, { lod: c.isPlayer || ultra() ? "hi" : "lo" }); scene.add(m.group); return m; });
  if (picture && ultra()) { picture.dress(scenery, track); models.forEach((m, i) => picture.adopt(m, race.cars[i] === race.player)); }
  showLine(); if (o.mode === "trial") { recorder = createRecorder(); showGhost(); }
  setCamera(settings.camera); rig.snap(race.player);
  renderer.compile(scene, camera); for (const m of old) { scene.remove(m.group); m.dispose(); }
  const record = o.mode === "trial" ? bests[bestKey(o)] : 0;
  if (Number.isFinite(record) && record > 0) race.player.bestLap = record;
  lights = -1; resultsAt = 0; hinted = false; mode = "race";
  ui.show("race", { race, mode: o.mode, laps: o.laps, splits: record && bests[bestKey(o) + "/splits"], goals: o.mode === "trial" ? goals(track, race.player.spec) : [] });
  input.setEnabled(true); audio.resume();
  if (document.hidden) pause();
}
function setCamera(name) {
  rig.mode = settings.camera = name; document.body.dataset.cam = name; save(); frameView();
  race?.cars.forEach((c, i) => c.isPlayer && models[i].setDriverView(name === "driver"));
  picture?.forget(); if (race) { rig.snap(race.player); rig.update(race.player, 0, view); }
}
const nextCamera = () => { const m = rig.modes; setCamera(m[(m.indexOf(rig.mode) + 1) % m.length]); };
function pause() { if (mode !== "race" || resultsAt < 0) return; mode = "pause"; input.setEnabled(false); audio.suspend(); ui.show("pause", { race }); }
function resume() { if (mode !== "pause") return; mode = "race"; last = 0; input.setEnabled(true); audio.resume(); ui.show("race", { race, mode: opts.mode, laps: opts.laps, resumed: true }); }
function quit() { if (race?.player.finished) scoreRace(); clearRace(); mode = "menu"; input.setEnabled(false); showroom.setCar(settings.car); ui.show("menu"); }

function applySetting(key, value) {
  settings[key] = value; save(); input.setSettings(settings);
  if (key === "sound") audio.setVolume(value);
  if (key === "camera") setCamera(value);
  if (key === "quality") { if (picture) picture.level = 3; ratio = maxRatio(); resize(true); buildWorld(); }
  if (key === "line") showLine();
  if (race && (key === "autoThrottle" || key === "steerHelp")) race.assists[key] = value;
}
function buildWorld() {
  if (scenery) { scene.remove(scenery.group); scenery.group.traverse(o => { o.geometry?.dispose(); const m = o.material; (Array.isArray(m) ? m : m ? [m] : []).forEach(x => { x.map?.dispose(); x.dispose(); }); }); }
  scenery = createScenery(track, { quality: settings.quality ? 1 : 0, groves: ultra() });
  scene.add(scenery.group); scene.fog = scenery.fog || null; lights = -1; picture?.refresh(); if (picture && ultra()) picture.dress(scenery, track);
}

function handleEvents() {
  for (const e of race.events) {
    if (e.type === "hit" && e.car === race.player) { if (!calm?.matches) rig.shake(e.force); audio.hit?.(e); }
    else if (e.type === "count") { if (e.n === 0) ui.flash("Go!", "go"); audio.ui(e.n ? "count" : "go"); }
    else if (e.type === "lap" && e.car === race.player) {
      const trial = opts.mode === "trial", beat = e.best && (e.lap > 1 || bests[bestKey(opts)]);
      let won = 0;
      if (trial && e.best) {
        // Keep the numeric record readable by older builds. Save both in one storage write.
        const key = bestKey(opts), list = goals(track, e.car.spec), before = medal(bests[key], list), now = medal(e.time, list);
        if (now > before) won = now;
        bests[key] = e.time;
        bests[key + "/splits"] = ui.bestSplits();
        saveBests();
        if (recorder?.lap?.time === e.time) { saveGhost(opts, recorder.lap); showGhost(); } else replay = null;
      }
      if (won) ui.flash(MEDALS[won - 1][1] + " medal", "medal " + MEDALS[won - 1][0]);
      else if (!trial && e.lap === opts.laps - 1) ui.flash(beat && e.lap > 1 ? "Final lap, and your best yet" : "Final lap", "final"); else if (trial ? beat : e.best && e.lap > 1) ui.flash("Best lap", "best");
      audio.ui("lap");
    }
    else if (e.type === "finish" && e.car === race.player) { resultsAt = race.time + 2.5; ui.flash(e.position === 1 ? "You won!" : "Finished", "finish"); audio.ui("finish"); }
    else if (e.type === "wrongway") ui.flash(e.on ? "Wrong way" : "", "wrongway");
  }
}

/* ── loop ── */
function frame(ms) {
  requestAnimationFrame(frame);
  const now = ms / 1000, raw = last ? now - last : 1 / 60; last = now;
  const dt = Math.min(raw, 1 / 15); clock += dt;
  resize(); view.aspect = W / H;
  if (mode === "race") tick(dt), raw < 0.25 && watchSpeed(raw);
  else if (mode === "pause" || mode === "results") { if (mode === "pause") input.read(dt, 0); draw(0); return; }
  else if (showroom) { showroom.update(dt, view.aspect); renderer.render(showroom.scene, showroom.camera); }
}
function tick(dt) {
  const c = input.read(dt, race.player.speed);
  const n = Math.max(1, Math.round(dt / STEP)); for (let i = 0; i < n; i++) { race.step(dt / n, c); recorder?.step(race.player); }   // whole frame, so the picture never judders
  const cars = race.cars; for (let i = 0; i < cars.length; i++) models[i].update(cars[i], dt);
  view.look = c.look; rig.update(race.player, dt, view);
  const on = race.phase === "countdown" ? Math.min(5, Math.floor((3 - race.countdown) / 0.6) + 1) : 0;
  if (on !== lights) scenery.setLights(lights = on);
  line?.update(race.player, dt); ghost?.show(replay && race.player.sim.running && replay.at(race.player.lapTime) ? replay.pose : null, dt, camera, race.player);
  scenery.update(camera, clock); effects.update(race, dt, camera);
  audio.frame(race, dt, rig.mode); ui.frame(race, dt); hud?.frame(race, dt, c);
  handleEvents(); race.events.length = 0;
  if (!hinted && race.phase === "racing") {                                          // still on the grid: say how to go
    if (race.player.speed > 3) hinted = true;
    else if (race.time > 2) { hinted = true; ui.flash(input.lastDevice === "keyboard" ? "Hold ↑ to accelerate" : input.lastDevice === "touch" ? "Slide up on Throttle to go" : "Press the throttle to go"); }
  }
  draw(dt);
  if (resultsAt && race.time > resultsAt) { resultsAt = 0; mode = "results"; input.setEnabled(false); audio.suspend(); ui.show("results", { results: scoreRace(), race, ...opts }); }
}

/* ── start ── */
async function boot() {
  if (PC) { for (const c of (await import("./pc/cars.js")).MORE) { CARS.push(c.spec); ENGINES[c.spec.id] = c.engine; addCar(c); } const rank = c => CLASSES.findIndex(k => k[0] === c.cls); CARS.sort((a, b) => rank(a) - rank(b)); knownCar(); }
  loadCup();
  ui = createUI(root, { cars: CARS, tracks: TRACKS, settings, on: {
    select: id => { settings.car = id; save(); showroom?.setCar(id); audio.ui("tick"); },
    start: o => { audio.unlock(); startRace(o).catch(failed); }, pause, resume, restart: () => startRace(opts).catch(failed), quit,
    cup: () => cup, newCup: o => { audio.unlock(); newCup(o).catch(failed); }, nextRound: () => { audio.unlock(); nextRound()?.catch(failed); }, setting: applySetting,
    record: (carId, trackId) => ({ time: bests[trackId + "/" + carId] || 0, goals: goals(getTrack(trackId), CARS.find(c => c.id === carId)) }),
    camera: nextCamera, reset: () => race?.resetCar(race.player) } });
  ui.show("loading");
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  } catch { ui.show("loading", { error: "This device can't draw 3D graphics, so the game can't start." }); return; }
  renderer.outputEncoding = THREE.sRGBEncoding; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1;
  audio.setVolume(settings.sound); addEventListener("pointerdown", () => audio.unlock(), { passive: true });
  input = createInput(root, settings); input.setEnabled(false);
  input.on("camera", nextCamera); input.on("reset", () => mode === "race" && race.resetCar(race.player)); input.on("pause", () => mode === "pause" ? resume() : pause());
  ui.progress(0.15, "Opening the garage"); await wait();
  await loadModels(CARS.length > FIELD ? [settings.car] : undefined);              // more cars than race at once: the others load when they are needed
  showroom = createShowroom(); showroom.environment(renderer); showroom.setCar(settings.car);
  ui.progress(0.5, "Building " + track.name); await wait();
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera(60, 1, 0.1, 2500); rig = createCameraRig(camera);
  scene.environment = showroom.scene.environment || null;
  buildWorld(); ui.progress(0.85, "Warming the tyres"); await wait();
  goals(track, CARS.find(c => c.id === settings.car));                             // works out the racing line now, not on the first tap in the garage
  if (PC) hud = (await import("./pc/hud.js")).createHud(root);
  if (PC) picture = (await import("./pc/render.js")).createPicture(renderer);
  effects = createEffects(track, { streaks: !picture }); scene.add(effects.group);
  resize(true); renderer.compile(scene, camera);
  ui.progress(1); mode = "menu"; ui.show("menu");
  requestAnimationFrame(frame);
}
document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
canvas.addEventListener("webglcontextlost", e => { e.preventDefault(); pause(); });
canvas.addEventListener("webglcontextrestored", () => setTimeout(() => {   // after three.js has restored itself
  if (!showroom || !scene) return;
  showroom.scene.environment = null; scene.environment = showroom.environment(renderer); ratio = maxRatio(); resize(true); picture?.refresh();
}, 0));

function failed(e) { console.error(e); ui?.show("loading", { error: "Something went wrong while loading. Close the game and open it again." }); }
window.__game = { get race() { return race; }, get renderer() { return renderer; }, get camera() { return camera; }, get scene() { return scene; }, get mode() { return mode; }, get rig() { return rig; }, settings, startRace, get track() { return track; }, get picture() { return picture; }, get line() { return line; }, get ghost() { return ghost; }, get replay() { return replay; }, tick, setCamera, applySetting, CARS };
boot().catch(failed);
