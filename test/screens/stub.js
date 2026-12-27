// Stand-in for main.js: real UI and input, a fake race, and a bright painted background.
import "../../js/stage.js";
import { TRACKS, getTrack } from "../../js/tracks.js";
import { createUI } from "../../js/ui.js";
import { createInput, upgrade } from "../../js/input.js";
import { createAudio } from "../../js/audio.js";
import { CARS } from "../../js/cars.js";

const track = getTrack("monza"), KEY = "garage-gp";
const settings = Object.assign({ camera: "chase", autoThrottle: false, controls: 2, steerHelp: true, driftButton: false, sound: 0.7, units: "km/h", steerSide: "left", quality: 1, car: "one1", track: "monza" }, upgrade(JSON.parse(localStorage.getItem(KEY) || "{}")));
const log = [], canvas = document.getElementById("view"), root = document.getElementById("ui");

function paint() {
  const w = canvas.width = canvas.clientWidth, h = canvas.height = canvas.clientHeight, g = canvas.getContext("2d");
  const fill = (c, pts) => { g.fillStyle = c; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.fill(); };
  const sky = g.createLinearGradient(0, 0, 0, h * .45); sky.addColorStop(0, "#7fc4f5"); sky.addColorStop(1, "#ffe9b8");
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  g.fillStyle = "#3f8f4a"; for (let x = 0; x < w; x += 34) { g.beginPath(); g.arc(x, h * .4, 26 + (x % 5) * 3, 0, 7); g.fill(); }
  g.fillStyle = "#8fc45a"; g.fillRect(0, h * .41, w, h);
  fill("#7d8285", [[w * .45, h * .42], [w * .55, h * .42], [w * 1.15, h], [-w * .15, h]]);
  g.fillStyle = "#fff"; for (let i = 0; i < 7; i++) g.fillRect(w / 2 - 3, h * (.45 + i * i * .012), 6, 4 + i * 3);
  const cx = document.body.dataset.screen === "menu" && w > h ? w * .28 : w / 2, cy = document.body.dataset.screen === "menu" ? h * (w > h ? .62 : .27) : h * .66, s = Math.min(w, h) / 390;
  fill("#00000050", [[cx - 80 * s, cy + 34 * s], [cx + 80 * s, cy + 34 * s], [cx + 66 * s, cy + 46 * s], [cx - 66 * s, cy + 46 * s]]);
  fill("#8e959b", [[cx - 74 * s, cy + 30 * s], [cx - 66 * s, cy - 4 * s], [cx - 34 * s, cy - 30 * s], [cx + 34 * s, cy - 30 * s], [cx + 66 * s, cy - 4 * s], [cx + 74 * s, cy + 30 * s]]);
  fill("#222", [[cx - 70 * s, cy + 20 * s], [cx - 46 * s, cy + 20 * s], [cx - 46 * s, cy + 42 * s], [cx - 70 * s, cy + 42 * s]]);
  fill("#222", [[cx + 70 * s, cy + 20 * s], [cx + 46 * s, cy + 20 * s], [cx + 46 * s, cy + 42 * s], [cx + 70 * s, cy + 42 * s]]);
}

const where = {}, MADE = [["bronze", "Bronze", 116], ["silver", "Silver", 104.7], ["gold", "Gold", 97.7]].map(([id, name, time]) => ({ id, name, time }));
function makeRace(o) {
  const cars = CARS.map((c, i) => ({ id: c.id, spec: c, isPlayer: c.id === o.carId, s: 5780 - i * 8, x: 0, z: 0, h: 0, speed: 0, gear: 1, rpm: .2, throttle: 0, slip: 0, draft: 0, surface: "road", lap: 1, lapTime: 0, lastLap: 0, bestLap: 0, position: i + 1, finished: false, wrongWay: false, sim: { dist: -i * 8 }, track: { s: 0 } }));
  const player = cars.find(c => c.isPlayer);
  const race = { track, cars, player, order: cars.slice(), phase: "countdown", countdown: 3, time: 0, events: [], mode: o.mode, laps: o.laps,
    results: () => cars.map((c, i) => ({ id: c.id, name: c.spec.name, position: i + 1, time: 331.42 + i * 2.1, bestLap: 108.2 + i * .73, gap: i * 2.13 })) };
  place(race); return race;
}
function place(race) { for (const c of race.cars) { track.at(c.s, 2, where); c.x = where.x; c.z = where.z; c.h = where.h; c.track.s = ((c.s % track.length) + track.length) % track.length; } }

const audio = createAudio();
let race = null, opts = null;
const on = {};
const ui = createUI(root, { cars: CARS, tracks: TRACKS, settings, on });
const input = createInput(root, settings); input.setEnabled(false);
Object.assign(on, {
  select: id => { log.push("select:" + id); settings.car = id; audio.ui("tick"); },
  start: o => { log.push("start:" + JSON.stringify(o)); opts = o; audio.unlock(); race = makeRace(o); ui.show("race", { race, mode: o.mode, laps: o.laps, goals: o.mode === "trial" ? MADE : [] }); input.setEnabled(true); paint(); },
  pause: () => { log.push("pause"); input.setEnabled(false); ui.show("pause", { race }); },
  resume: () => { log.push("resume"); input.setEnabled(true); ui.show("race", { race, mode: opts.mode, laps: opts.laps, resumed: true }); },
  restart: () => { log.push("restart"); on.start(opts); }, quit: () => { log.push("quit"); input.setEnabled(false); ui.show("menu"); paint(); },
  record: carId => ({ time: carId === "one1" ? 103.21 : 0, goals: MADE }),
  setting: (k, v) => { log.push(`setting:${k}=${v}`); settings[k] = v; localStorage.setItem(KEY, JSON.stringify(settings)); input.setSettings(settings); if (k === "sound") audio.setVolume(v); },
  cup: () => window.CUP || null, newCup: o => log.push("newCup:" + JSON.stringify(o)), nextRound: () => log.push("nextRound"),
  camera: () => log.push("camera"), reset: () => log.push("reset")
});
input.on("camera", on.camera); input.on("reset", on.reset); input.on("pause", () => document.body.dataset.screen === "pause" ? on.resume() : on.pause());
addEventListener("resize", paint);
ui.show("loading"); ui.progress(.5, "Building Monza"); paint();

window.T = { log, on, ui, input, audio, settings, track, CARS, paint, get race() { return race; }, menu() { ui.show("menu"); paint(); },
  // put the fake race into an interesting state
  drive(state = {}) {
    Object.assign(race, { phase: "racing", time: 140 }); race.cars.forEach((c, i) => { c.s = 900 + i * 260; c.sim.dist = c.isPlayer ? 1500 : c.s; }); race.order.sort((a, b) => b.sim.dist - a.sim.dist); place(race);
    Object.assign(race.player, { speed: 71.4, gear: 5, rpm: .93, lap: 2, lapTime: 31.42, lastLap: 109.31, bestLap: 108.2, position: 3, draft: .7 }, state);
    ui.frame(race, 1 / 60);
  },
  results() { input.setEnabled(false); ui.show("results", { results: race.results(), race, ...opts }); }
};
