// All sound is synthesised here with WebAudio. Engines are short loops built in code (two per car, low and high revs),
// pitched with playbackRate, so only a few dozen nodes ever run.
const SR = 22050, CYCLES = 8;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

// banks: a V12 is two sixes, each with its own exhaust. How strongly you hear one bank (half the firing rate) and its halves: growl instead of a whine.
// cyl: firing pulses per two crank turns. burble: half-order content (uneven exhaust pulses). formants: exhaust resonances in Hz.
export const ENGINES = {
  one1:       { cyl: 8,  redline: 8250, burble: 0.28, formants: [170, 620, 1500], roll: 0.95, grit: 0.22, drive: 1.7, turbo: 1.0 },
  gt3rs:      { cyl: 6,  redline: 9000, burble: 0.12, formants: [420, 1350, 2900], roll: 0.62, grit: 0.16, drive: 1.5, turbo: 0 },
  amggt:      { cyl: 8,  redline: 7000, burble: 0.85, formants: [100, 390, 950], roll: 1.1, grit: 0.3, drive: 2.0, turbo: 0.35 },
  murcielago: { cyl: 12, redline: 8000, burble: 0.07, formants: [210, 560, 1400], roll: 1, grit: 0.45, drive: 1.9, turbo: 0, banks: 1.7 },
  p1gtr:      { cyl: 8,  redline: 8100, burble: 0.14, formants: [290, 1050, 2300], roll: 0.72, grit: 0.34, drive: 2.3, turbo: 0.75 }
};
export const REF = [2800, 6500];

function random(seed) { return () => ((seed = (seed * 16807) % 2147483647) / 2147483647); }
// one seamless loop of CYCLES engine cycles at `rpm`
export function engineLoop(e, rpm, sr = SR) {
  const n = Math.round(CYCLES * 120 / rpm * sr), out = new Float32Array(n), rnd = random(e.cyl * 977 + Math.round(rpm));
  const cycleHz = rpm / 120;
  for (let h = 1; h * cycleHz < 5200; h++) {
    const f = h * cycleHz, m = h / e.cyl;
    let a = h % e.cyl === 0 ? 1 / Math.pow(m, e.roll)
      : h % (e.cyl / 2) === 0 ? (0.12 + 0.55 * e.burble) / Math.pow(Math.max(1, m), e.roll)
      : e.burble * (h % 2 ? 0.2 : 0.34) / (1 + m * m) + 0.012 / (1 + m);
    if (e.banks && h % 3 === 0 && h % e.cyl) a += e.banks * (h % 6 ? 0.7 : 1) / (1 + m * m);
    let res = 0.3; for (let i = 0; i < 3; i++) res += (1 - i * 0.22) * Math.exp(-(((f - e.formants[i]) / (e.formants[i] * 0.38)) ** 2));
    a *= res * clamp((f - 25) / 40);
    if (a < 0.004) continue;
    const phase = h % e.cyl === 0 ? m * m * 0.7 + rnd() * 0.5 : rnd() * 6.283, step = 6.283185307 * h * CYCLES / n;
    let c = Math.cos(phase), s = Math.sin(phase); const dc = Math.cos(step), ds = Math.sin(step);
    for (let i = 0; i < n; i++) { out[i] += a * c; const t = c * dc - s * ds; s = s * dc + c * ds; c = t; }   // rotating phasor, cheaper than Math.cos
  }
  // exhaust breath: soft noise pulsing with each firing
  let lp = 0, peak = 0;
  for (let i = 0; i < n; i++) {
    lp += 0.28 * (rnd() * 2 - 1 - lp);
    const pulse = 0.5 + 0.5 * Math.cos(6.283185307 * e.cyl * CYCLES * i / n);
    out[i] += lp * pulse ** 3 * e.grit * 7;
    peak = Math.max(peak, Math.abs(out[i]));
  }
  // gentle saturation, then level every loop to the same loudness
  let rms = 0;
  for (let i = 0; i < n; i++) { out[i] = Math.tanh(out[i] / peak * e.drive * 1.6); rms += out[i] * out[i]; }
  const g = 0.3 / Math.sqrt(rms / n);
  for (let i = 0; i < n; i++) out[i] = clamp(out[i] * g, -0.98, 0.98);
  return out;
}

export function createAudio(opt = {}) {
  let ctx = opt.context || null, volume = 0.7, muted = false, n = null, player = null, lastGear = null, lastNow = 0, wasHit = 0;
  const loops = {}, rivals = [], near = [null, null];

  function buffer(data, rate = SR) { const b = ctx.createBuffer(1, data.length, rate); b.getChannelData(0).set(data); return b; }
  const engine = id => ENGINES[id] ? id : "one1";
  const loop = (id, k) => loops[id + k] ||= buffer(engineLoop(ENGINES[id], REF[k]));
  const gain = (to, v = 0) => { const g = ctx.createGain(); g.gain.value = v; g.connect(to); return g; };
  const filter = (to, type, freq, q = 0.7) => { const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; f.connect(to); return f; };
  function source(buf, to, rate = 1) { const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.playbackRate.value = rate; s.connect(to); s.start(); return s; }
  const set = (param, v, tc = 0.04) => param.setTargetAtTime(v, ctx.currentTime, tc);

  function build() {
    const limit = ctx.createDynamicsCompressor();
    limit.threshold.value = -10; limit.knee.value = 8; limit.ratio.value = 12; limit.attack.value = 0.003; limit.release.value = 0.18;
    limit.connect(ctx.destination);
    const master = gain(limit, volume * volume * 0.9 + volume * 0.1);
    n = { master, world: gain(master, muted ? 0 : 1), ui: gain(master, 1) };
    const white = new Float32Array(SR * 2), rnd = random(12345);
    for (let i = 0; i < white.length; i++) white[i] = rnd() * 2 - 1;
    n.white = buffer(white);
    // kerb: one soft thump per loop, ten loops a second
    const thump = new Float32Array(SR / 10);
    for (let i = 0; i < thump.length; i++) { const t = i / SR; thump[i] = Math.sin(6.283 * 62 * t) * Math.exp(-t * 45) + white[i] * 0.25 * Math.exp(-t * 90); }
    n.noise = ctx.createBufferSource(); n.noise.buffer = n.white; n.noise.loop = true; n.noise.start();
    const layer = (type, freq, q) => { const g = gain(n.world), f = filter(g, type, freq, q); n.noise.connect(f); return { f, g }; };
    n.wind = layer("lowpass", 500, 0.5);
    n.gravel = layer("bandpass", 420, 0.8);
    n.turbo = layer("bandpass", 3000, 14);
    const squeal = gain(n.world);
    n.squeal = { g: squeal, a: filter(squeal, "bandpass", 920, 18), b: filter(squeal, "bandpass", 1390, 22) };
    n.noise.connect(n.squeal.a); n.noise.connect(n.squeal.b);
    n.kerb = { g: gain(n.world) }; n.kerb.s = source(buffer(thump), n.kerb.g);
  }

  // one engine voice: low and high loop, crossfaded, through a lowpass that opens with the throttle
  function voice(id, pan) {
    const out = pan ? ctx.createStereoPanner?.() || null : null;
    if (out) out.connect(n.world);
    const level = gain(out || n.world), tone = filter(level, "lowpass", 1200, 0.6);
    const v = { id, level, tone, pan: out, g: [], s: [] };
    for (const k of pan ? [1] : [0, 1]) { v.g[k] = gain(tone, pan ? 1 : 0); v.s[k] = source(loop(id, k), v.g[k]); }
    return v;
  }
  function drop(v) { if (!v) return; v.s.forEach(s => { s.stop(); s.disconnect(); }); v.level.disconnect(); v.tone.disconnect(); v.pan?.disconnect(); }

  // short sounds
  function tone(freq, dur, vol, { to = n.ui, type = "sine", slide = 0, at = 0 } = {}) {
    const t = ctx.currentTime + at, o = ctx.createOscillator(), g = gain(to);
    o.type = type; o.frequency.setValueAtTime(freq, t); if (slide) o.frequency.exponentialRampToValueAtTime(slide, t + dur);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    o.connect(g); o.start(t); o.stop(t + dur + 0.02); o.onended = () => g.disconnect();
  }
  function burst(freq, dur, vol, type = "lowpass", q = 0.7) {
    const t = ctx.currentTime, g = gain(n.world), f = filter(g, type, freq, q), s = ctx.createBufferSource();
    s.buffer = n.white; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    s.connect(f); s.start(t, Math.random()); s.stop(t + dur); s.onended = () => { g.disconnect(); f.disconnect(); };
  }

  const running = () => ctx && n && (ctx.state === "running" || !!opt.context);
  function unlock() {
    try {
      if (!ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ctx = new C(); }
      if (ctx.state !== "running" && !opt.context) ctx.resume()?.catch(() => {});
      if (!n) build();
    } catch { /* no sound on this device */ }
  }

  function ui(name) {
    if (!running()) return;
    if (name === "tick") tone(1500, 0.045, 0.14, { type: "triangle", slide: 1100 });
    else if (name === "count") tone(440, 0.22, 0.34, { type: "triangle" });
    else if (name === "go") { tone(880, 0.55, 0.34, { type: "triangle" }); tone(1320, 0.55, 0.12); }
    else if (name === "lap") { tone(1047, 0.16, 0.18); tone(1568, 0.3, 0.16, { at: 0.11 }); }
    else if (name === "finish") [523, 659, 784, 1047].forEach((f, i) => tone(f, i === 3 ? 0.8 : 0.2, 0.22, { type: "triangle", at: i * 0.14 }));
  }

  function hit(e) {
    if (!running() || muted || ctx.currentTime - wasHit < 0.09) return;
    wasHit = ctx.currentTime;
    const f = clamp(e.force);
    tone(120, 0.18, 0.18 + 0.4 * f, { to: n.world, slide: 45 });
    burst(e.wall ? 1700 : 2600, 0.09 + 0.2 * f, 0.15 + 0.45 * f);
  }

  function engineFrame(v, rpm01, throttle, vol) {
    const e = ENGINES[v.id], rpm = Math.max(e.redline * 0.14, clamp(rpm01, 0, 1.03) * e.redline);
    if (v.g[0]) {
      const x = clamp((rpm - 3400) / 2000), a = x * x * (3 - 2 * x);
      set(v.g[0].gain, Math.cos(a * Math.PI / 2)); set(v.g[1].gain, Math.sin(a * Math.PI / 2));
      set(v.s[0].playbackRate, rpm / REF[0], 0.025);
    }
    set(v.s[1].playbackRate, rpm / REF[1], 0.025);
    set(v.tone.frequency, 500 + rpm * 0.12 + throttle * (1500 + rpm * 0.45), 0.05);
    set(v.level.gain, vol, 0.05);
  }

  function frame(race, dt = 1 / 60, camMode = "chase") {
    if (!running()) return;
    const p = race?.player; if (!p) return;
    const id = engine(p.spec?.id || p.id), e = ENGINES[id];
    if (player?.id !== id) { drop(player); player = voice(id); lastGear = p.gear; }
    const speed = Math.abs(p.speed), cam = camMode === "driver" ? 1.18 : camMode === "far" ? 0.8 : 1;
    const shifting = ctx.currentTime - lastNow < 0.1;
    if (p.gear !== lastGear) {
      if (lastGear > 0 && p.gear > 0) {
        lastNow = ctx.currentTime;
        if (p.gear > lastGear) burst(e.turbo ? 3600 : 420, e.turbo ? 0.14 : 0.07, e.turbo ? 0.05 + 0.08 * e.turbo : 0.16, e.turbo ? "bandpass" : "lowpass", 1.2);
        else tone(95, 0.09, 0.2, { to: n.world, slide: 60 });
      }
      lastGear = p.gear;
    }
    engineFrame(player, p.rpm, p.throttle, (0.3 + 0.36 * p.throttle + 0.12 * p.rpm) * cam * (shifting ? 0.45 : 1));
    set(n.turbo.f.frequency, 1700 + 4200 * p.rpm, 0.2); set(n.turbo.g.gain, e.turbo * p.throttle * p.rpm * p.rpm * 0.22, 0.25);
    const onGravel = p.surface === "gravel", onGrass = p.surface === "grass", hard = !onGravel && !onGrass;
    const slide = hard ? clamp((p.slip - 0.18) * 1.6) * clamp(speed / 14) : 0;
    set(n.squeal.g.gain, slide * 1.5, 0.05); set(n.squeal.a.frequency, 800 + 260 * p.slip + speed * 1.5); set(n.squeal.b.frequency, 1250 + 320 * p.slip);
    set(n.wind.g.gain, clamp(speed / 90) ** 2 * 0.42, 0.1); set(n.wind.f.frequency, 300 + speed * 14, 0.1);
    set(n.kerb.g.gain, p.surface === "kerb" ? clamp(speed / 25) * 0.55 : 0, 0.02); set(n.kerb.s.playbackRate, clamp(speed / 22, 0.5, 4), 0.05);
    set(n.gravel.g.gain, clamp(speed / 30) * (onGravel ? 1.1 : onGrass ? 0.45 : 0), 0.06); set(n.gravel.f.frequency, onGravel ? 650 : 260, 0.1);

    // the two nearest rivals, quieter with distance, panned to their side
    near[0] = near[1] = null; let d0 = 70 * 70, d1 = 70 * 70;
    for (const c of race.cars) {
      if (c === p) continue;
      const d = (c.x - p.x) ** 2 + (c.z - p.z) ** 2;
      if (d < d0) { d1 = d0; near[1] = near[0]; d0 = d; near[0] = c; } else if (d < d1) { d1 = d; near[1] = c; }
    }
    for (let i = 0; i < 2; i++) {
      // keep a car in the same voice while it stays among the two nearest
      let v = rivals[i];
      const stays = v && (near[0]?.id === v.car || near[1]?.id === v.car);
      if (!stays) {
        const c = near.find(q => q && rivals[1 - i]?.car !== q.id);
        if (c) { const rid = engine(c.spec?.id || c.id); if (v?.id !== rid) { drop(v); v = rivals[i] = voice(rid, true); } v.car = c.id; }
        else if (v) v.car = null;
      }
      if (!v) continue;
      const c = v.car && (near[0]?.id === v.car ? near[0] : near[1]?.id === v.car ? near[1] : null);
      if (!c) { set(v.level.gain, 0, 0.1); continue; }
      const dx = c.x - p.x, dz = c.z - p.z, dist = Math.hypot(dx, dz);
      engineFrame(v, c.rpm, c.throttle, 0.34 / (1 + dist / 9) * clamp((70 - dist) / 20));
      if (v.pan) set(v.pan.pan, clamp((dx * Math.sin(p.h) + dz * Math.cos(p.h)) / 12, -0.9, 0.9), 0.08);
    }
  }

  function setVolume(v) { volume = clamp(v); if (n) set(n.master.gain, volume * volume * 0.9 + volume * 0.1); }
  function quiet(q) { muted = q; if (n) set(n.world.gain, q ? 0 : 1, 0.03); }

  if (!opt.context && typeof window !== "undefined") {
    // iPhone only starts audio from a real tap; also come back after a call or app switch
    for (const t of ["touchend", "click", "keydown"]) addEventListener(t, unlock, { passive: true });
    document.addEventListener("visibilitychange", () => { if (ctx && !document.hidden) ctx.resume()?.catch(() => {}); else ctx?.suspend()?.catch(() => {}); });
    addEventListener("gp:ui", e => ui(e.detail));
  }
  return { unlock, frame, ui, hit, setVolume, suspend: () => quiet(true), resume: () => { quiet(false); if (ctx && !opt.context && ctx.state !== "running") ctx.resume()?.catch(() => {}); }, get context() { return ctx; } };
}
