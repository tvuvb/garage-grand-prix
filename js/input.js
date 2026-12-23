// Controls: touch (one thumb steers, the other works the pedals and drift), keyboard and gamepad. Every output is a smooth amount.
import { point, rect, onTurn } from "./stage.js";
// A pedal is always at zero where the thumb lands; TRAVEL px up from there is everything. PEDAL_RATE = how fast the output follows, per second.
// SWAP = px past the middle of the gap before the other pedal takes over. PAST = px beyond full before Drift can start.
const LOCK = 70, TRAVEL = 56, PEDAL_RATE = 20, SWAP = 16, PAST = 12, REACH = 14;
const clamp = (v, a = -1, b = 1) => Math.min(b, Math.max(a, v));
const toward = (v, t, step) => v < t ? Math.min(t, v + step) : Math.max(t, v - step);
// Settings saved before the player had the throttle carry the old automatic default: drop it, once (main.js then adds controls: 2).
export const upgrade = saved => { if (!saved.controls) delete saved.autoThrottle; return saved; };
export const steerCurve = x => Math.sign(x) * Math.pow(Math.min(1, Math.abs(x)), 1.35);

// One table per kind of device. {axis, dead, curve} = stick or wheel; {button} = button or trigger;
// {axis, range:[released, floored]} = a separate pedal axis (swap the range to invert); {axis, invert:true} flips steering.
export const PROFILES = {
  standard: { steer: { axis: 0, dead: 0.12, curve: 1.7 }, throttle: { button: 7 }, brake: { button: 6 }, handbrake: { button: 0 }, handbrake2: { button: 2 }, look: { button: 4 }, camera: { button: 3 }, reset: { button: 8 }, pause: { button: 9 } },
  wheel: { steer: { axis: 0, dead: 0, curve: 1, invert: false }, throttle: { axis: 2, range: [1, -1] }, brake: { axis: 5, range: [1, -1] }, handbrake: { button: 0 }, look: { button: 4 }, camera: { button: 3 }, reset: { button: 8 }, pause: { button: 9 } }
};
const WHEELS = /wheel|g2[579]|g920|g923|t150|t300|t-gt|fanatec|thrustmaster|logitech.*driving/i;

const KEYS = { ArrowLeft: "left", KeyA: "left", ArrowRight: "right", KeyD: "right", ArrowUp: "up", KeyW: "up", ArrowDown: "down", KeyS: "down", Space: "hand", KeyB: "look" };
const TAPS = { KeyC: "camera", KeyR: "reset", KeyP: "pause", Escape: "pause" };
const icon = d => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const BUTTONS = [
  ["camera", "Change camera", icon('<path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.5"/>')],
  ["look", "Look back (hold)", icon('<path d="M9 5L4 10l5 5M4 10h10a5 5 0 010 10h-3"/>')],
  ["reset", "Put car back on track", icon('<path d="M5 12a7 7 0 102-5M7 2v5h5"/>')],
  ["pause", "Pause", icon('<path d="M8 5v14M16 5v14"/>')]
];

export function createInput(el, settings) {
  const host = el.tagName === "CANVAS" ? el.parentNode : el;
  const layer = document.createElement("div");
  layer.className = "ctl";
  layer.innerHTML = `<div class="steer-hint" aria-hidden="true"><i></i><b></b><i></i></div><div class="stick" aria-hidden="true"><i></i></div>
    <div class="pads"><div class="pad brake"><s></s><span>Brake</span></div><div class="pad drift"><span>Drift</span></div><div class="pad gas"><s></s><span>Throttle</span></div></div>
    <div class="keys">${BUTTONS.map(([k, label, svg]) => `<button type="button" data-k="${k}" aria-label="${label}">${svg}</button>`).join("")}</div>`;
  host.appendChild(layer);
  const $ = s => layer.querySelector(s);
  const stick = $(".stick"), knob = stick.firstChild, pads = { brake: $(".brake"), drift: $(".drift"), gas: $(".gas") };
  const fills = { brake: pads.brake.firstChild, gas: pads.gas.firstChild }, shown = {};

  const out = { steer: 0, throttle: 0, brake: 0, handbrake: 0, look: 0 };
  const listeners = {}, keys = {}, pointers = new Map();
  let enabled = true, steering = null, rects = null, padPrev = {}, seen = new Set();
  const k = { steer: 0, throttle: 0, brake: 0, hand: 0 };                  // keyboard, ramped
  let touchSteer = 0, touchGas = 0, touchBrake = 0;
  const touchy = "ontouchstart" in window || navigator.maxTouchPoints > 0;
  const api = { read, setSettings, setEnabled, on: (name, fn) => { (listeners[name] ||= []).push(fn); }, lastDevice: touchy ? "touch" : "keyboard" };
  const emit = name => (listeners[name] || []).forEach(f => f());
  const screen = () => document.body.dataset.screen;                        // set by ui.js
  const active = () => enabled && (!screen() || screen() === "race");

  function device(name) { if (api.lastDevice !== name) { api.lastDevice = name; layer.dataset.device = name; } }
  layer.dataset.device = api.lastDevice;

  function setSettings(s) {
    settings = s;
    layer.dataset.side = s.steerSide === "right" ? "right" : "left";
    layer.dataset.auto = s.autoThrottle === false ? "0" : "1";
    layer.dataset.drift = s.driftButton ? "1" : "0";
    release();
  }
  function setEnabled(v) { enabled = !!v; layer.hidden = !enabled; release(); }

  /* ── touch ── */
  const within = (r, x, y, m) => !!r && x >= r.left - m && x <= r.right + m && y >= r.top - m && y <= r.bottom + m;
  // In the game's own coordinates. pads[n] = where a thumb counts, face[n] = the drawn pedal, roll = where a thumb sliding off a pedal is on Drift.
  function measure() {
    const box = rect(layer); rects = { box, face: {} };
    for (const n in pads) {
      const r = rect(pads[n]); if (!r.width) continue;
      const q = rects[n] = { left: r.left, right: r.right, top: r.top, bottom: r.bottom };
      if (n !== "drift") { rects.face[n] = r; q.bottom = box.bottom; if (box.right - q.right < 100) q.right = box.right; if (q.left - box.left < 100) q.left = box.left; }   // reach the screen edge, past the camera cut-out
    }
    const { drift } = rects, { gas, brake } = rects.face, out = layer.dataset.side === "left" ? 1 : -1;      // out: +1 = the pedals' edge is to the right
    if (gas && brake) rects.mid = out > 0 ? (brake.right + gas.left) / 2 : (gas.right + brake.left) / 2;
    if (drift && gas) rects.roll = { left: drift.left - REACH, right: drift.right + REACH, top: drift.top - 60, bottom: drift.bottom - 6 };      // above both pedals: a thumb must really reach it
    else if (drift) {                                                       // automatic: beside Brake, down to the edge
      const roll = rects.roll = { left: drift.left - REACH, right: drift.right + REACH, top: drift.top - REACH, bottom: box.bottom };
      roll[out > 0 ? "right" : "left"] = out > 0 ? drift.right + 4 : drift.left - 4;
    }
  }
  function zones(p, x, y) {
    const { brake, gas, drift, roll, mid } = rects, out = layer.dataset.side === "left" ? 1 : -1;
    const past = gas ? (x - mid) * out : -Infinity;                          // + on the throttle's side of the gap
    const was = p.ped, slid = p.drift;
    if (was) {                                                              // once on a pedal the thumb keeps it, wherever it slides
      p.drift = within(roll, x, y, 0) && (!gas || p.low - y >= TRAVEL + PAST);
      if (!p.drift && Math.abs(past) > SWAP) p.ped = past > 0 ? "gas" : "brake";       // sideways swaps pedals, up is Drift
    } else if (!(p.drift = within(drift, x, y, 0))) {
      p.ped = past > 0 && within(gas, x, y, 6) ? "gas" : within(brake, x, y, REACH) ? "brake" : within(gas, x, y, 6) ? "gas" : null;
      p.drift = !p.ped && within(drift, x, y, REACH);
    }
    if (p.ped !== was) { p.zero = p.low = y; p.amount = 0; }                 // every new press starts at zero
    else if (p.ped && slid && !p.drift) p.zero = y + p.amount * TRAVEL;      // back from Drift: carry on from the same amount
    if (p.ped && !(p.drift && slid)) {                                      // on Drift the pedal keeps its last amount
      p.low = Math.max(p.low, y);                                            // low = the lowest the thumb has been
      p.zero = clamp(p.zero, y, y + TRAVEL);                                 // zero follows the thumb past either end, so easing off answers at once
      p.amount = (p.zero - y) / TRAVEL;
    }
  }
  function paint() {
    let b = false, d = false, g = false;
    for (const p of pointers.values()) { b ||= p.ped === "brake"; d ||= p.drift; g ||= p.ped === "gas"; }
    pads.brake.classList.toggle("on", b); pads.drift.classList.toggle("on", d); pads.gas.classList.toggle("on", g);
  }
  function placeStick(p) {
    const b = rects.box;
    stick.style.transform = `translate(${p.ox - b.left}px,${p.oy - b.top}px)`;
    knob.style.transform = `translate(${clamp((p.x - p.ox) / LOCK) * LOCK}px,0)`;
  }
  layer.addEventListener("pointerdown", e => {
    e.preventDefault();
    if (e.pointerType !== "mouse") device("touch");
    if (!active()) return;
    const btn = e.target.closest("button");
    measure();
    const p = { id: e.pointerId, ...point(e.clientX, e.clientY) };
    if (btn) {
      p.button = btn.dataset.k; btn.classList.add("on");
    } else {
      const left = p.x < rects.box.left + rects.box.width / 2;
      const onPad = within(rects.brake, p.x, p.y, 0) || within(rects.drift, p.x, p.y, 0) || within(rects.gas, p.x, p.y, 0);   // pads may reach over the middle
      if (!onPad && left === (layer.dataset.side === "left")) {
        if (steering) pointers.delete(steering.id);
        p.steer = true; p.ox = p.x; p.oy = p.y; steering = p; stick.classList.add("on"); placeStick(p);
      } else zones(p, p.x, p.y);
    }
    pointers.set(e.pointerId, p); try { layer.setPointerCapture(e.pointerId); } catch { /* synthetic event */ } paint();
    if (p.button && p.button !== "look") emit(p.button);                    // last: pausing releases every pointer
  });
  layer.addEventListener("pointermove", e => {
    const p = pointers.get(e.pointerId); if (!p) return;
    const at = point(e.clientX, e.clientY); p.x = at.x;
    if (p.steer) {
      const dx = p.x - p.ox; if (Math.abs(dx) > LOCK) p.ox = p.x - Math.sign(dx) * LOCK;      // the origin follows an overshooting thumb
      placeStick(p);
    } else if (!p.button) { zones(p, at.x, at.y); paint(); }
  });
  function lift(id) {
    const p = pointers.get(id); if (!p) return;
    pointers.delete(id);
    if (p === steering) { steering = null; stick.classList.remove("on"); }
    if (p.button) layer.querySelector(`[data-k="${p.button}"]`).classList.remove("on");
    paint();
  }
  for (const t of ["pointerup", "pointercancel", "lostpointercapture"]) layer.addEventListener(t, e => lift(e.pointerId));
  layer.addEventListener("click", e => { const b = e.target.closest("button"); if (b && e.detail === 0 && b.dataset.k !== "look") emit(b.dataset.k); });  // keyboard activation
  for (const t of ["touchstart", "touchmove", "touchend"]) layer.addEventListener(t, e => e.cancelable && e.preventDefault(), { passive: false });   // no selection, magnifier, zoom or edge swipe
  layer.addEventListener("contextmenu", e => e.preventDefault());
  document.addEventListener("gesturestart", e => e.preventDefault());

  function release() {
    for (const id of [...pointers.keys()]) lift(id);
    for (const n in keys) keys[n] = false;
    k.steer = k.throttle = k.brake = k.hand = touchSteer = touchGas = touchBrake = 0;
    out.steer = out.throttle = out.brake = out.handbrake = out.look = 0;
    fill("brake", 0); fill("gas", 0);
  }
  addEventListener("blur", release);
  onTurn(release);
  addEventListener("orientationchange", release);
  matchMedia("(orientation: portrait)").addEventListener?.("change", release);
  document.addEventListener("visibilitychange", () => document.hidden && release());

  /* ── keyboard ── */
  addEventListener("keydown", e => {
    if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
    const tap = TAPS[e.code];
    if (tap === "pause" && (screen() === "pause" || active())) { e.preventDefault(); if (!e.repeat) emit("pause"); return; }
    if (!active()) return;
    if (tap) { e.preventDefault(); if (!e.repeat) emit(tap); return; }
    const name = KEYS[e.code]; if (!name) return;
    if (name === "hand" && e.target.closest?.("button")) e.target.blur();
    e.preventDefault(); keys[e.code] = true; device("keyboard");
  });
  addEventListener("keyup", e => { keys[e.code] = false; });
  const held = name => { for (const c in keys) if (keys[c] && KEYS[c] === name) return 1; return 0; };

  /* ── gamepad ── */
  const pad = { steer: 0, throttle: 0, brake: 0, handbrake: 0, look: 0 };
  function value(gp, m) {
    if (!m) return 0;
    if (m.button != null) return gp.buttons[m.button]?.value || 0;
    const a = gp.axes[m.axis] ?? 0;
    if (m.range) {                                                          // browsers report 0 until a pedal first moves
      const key = gp.index + ":" + m.axis; if (a !== 0) seen.add(key);
      return seen.has(key) ? clamp((a - m.range[0]) / (m.range[1] - m.range[0]), 0, 1) : 0;
    }
    const x = Math.max(0, Math.abs(a) - m.dead) / (1 - m.dead);
    return Math.sign(a) * Math.pow(Math.min(1, x), m.curve) * (m.invert ? -1 : 1);
  }
  function readPad(pauseOnly) {                                               // paused: only listen for the Pause button, so a gamepad can resume
    pad.steer = pad.throttle = pad.brake = pad.handbrake = pad.look = 0;
    const list = navigator.getGamepads?.(); if (!list) return;
    let gp = null; for (const g of list) if (g && g.connected) { gp = g; break; }
    if (!gp) return;
    const p = gp.mapping !== "standard" && WHEELS.test(gp.id) ? PROFILES.wheel : PROFILES.standard;
    pad.steer = value(gp, p.steer); pad.throttle = value(gp, p.throttle); pad.brake = value(gp, p.brake);
    pad.handbrake = Math.max(value(gp, p.handbrake), value(gp, p.handbrake2)); pad.look = value(gp, p.look) > 0.5 ? 1 : 0;
    for (const name of ["camera", "reset", "pause"]) { const down = value(gp, p[name]) > 0.5; if (down && !padPrev[name] && (!pauseOnly || name === "pause")) emit(name); padPrev[name] = down; }
    if (Math.abs(pad.steer) > 0.05 || pad.throttle > 0.05 || pad.brake > 0.05) device("gamepad");
  }

  function fill(n, v) { const q = Math.round(v * 20) / 20; if (q !== shown[n]) { shown[n] = q; fills[n].style.transform = `scaleY(${q})`; } }

  function read(dt = 1 / 60, speed = 0) {
    if (!active()) { if (screen() === "pause") readPad(true); out.steer = out.throttle = out.brake = out.handbrake = out.look = 0; return out; }
    readPad();
    // keyboard: slower to wind on at speed, quick to return
    const want = held("right") - held("left"), fast = clamp(Math.abs(speed) / 80, 0, 1);
    const rate = !want ? 7 : k.steer * want < 0 ? 9 - 3 * fast : 5 - 2.6 * fast;
    k.steer = toward(k.steer, want, rate * dt);
    k.throttle = toward(k.throttle, held("up"), 6 * dt);
    k.brake = held("down") ? Math.min(1, Math.max(0.4, k.brake) + 3.5 * dt) : toward(k.brake, 0, 10 * dt);
    k.hand = toward(k.hand, held("hand"), 12 * dt);
    // touch
    let brake = 0, gas = 0, hand = 0, look = 0;
    for (const p of pointers.values()) {
      if (p.ped === "brake") brake = Math.max(brake, p.amount);
      if (p.ped === "gas") gas = Math.max(gas, p.amount);
      if (p.drift) hand = 1;
      if (p.button === "look") look = 1;
    }
    touchBrake = toward(touchBrake, brake, PEDAL_RATE * dt);
    touchGas = toward(touchGas, gas, PEDAL_RATE * dt);
    if (steering) touchSteer = steerCurve((steering.x - steering.ox) / LOCK);
    else touchSteer = toward(touchSteer, 0, 9 * dt);
    out.steer = clamp(steering || touchSteer ? touchSteer : pad.steer || k.steer);
    out.brake = Math.max(touchBrake, pad.brake, k.brake);
    out.handbrake = Math.max(hand, pad.handbrake, k.hand);
    // Only report the driver's pedal. The physics assist handles automatic acceleration.
    out.throttle = Math.max(touchGas, pad.throttle, k.throttle);
    out.look = look || pad.look || held("look") ? 1 : 0;
    fill("brake", out.brake); fill("gas", out.throttle);
    return out;
  }

  Object.defineProperty(api, "layout", { get() {
    measure();
    return { side: layer.dataset.side, lock: LOCK, brake: rects.brake, drift: rects.drift || null, throttle: rects.gas || null };
  } });
  setSettings(settings);
  return api;
}
